#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// OLED settings
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
#define SCREEN_ADDRESS 0x3C
#define SDA_PIN 4
#define SCL_PIN 5

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

// Pin definitions
const int AUDIO_OUT = 25;
const int LED1_PIN = 12;
const int LED2_PIN = 16;

// Encoder 1 (Detune Amount)
const int ENC1_CLK = 21;
const int ENC1_DT = 22;
const int ENC1_SW = 26;

// Encoder 2 (Frequency)
const int ENC2_CLK = 23;
const int ENC2_DT = 18;
const int ENC2_SW = 27;

// Encoder states
int enc1LastCLK, enc2LastCLK;
float detuneAmount = 0.0;
const float DEFAULT_DETUNE = 0.0;
int currentFreqIndex = 0;

// LED envelope followers
float ledEnvelope1 = 0.0;
float ledEnvelope2 = 0.0;

// LFO (Low Frequency Oscillator) for movement
float lfoPhase1 = 0.0;
float lfoPhase2 = 0.0;
float lfoPhase3 = 0.0;

// Healing frequencies
struct HealingFreq {
  const char* name;
  float freq;
};

HealingFreq frequencies[9] = {
  {"528", 528.0},
  {"432", 432.0},
  {"417", 417.0},
  {"396", 396.0},
  {"639", 639.0},
  {"741", 741.0},
  {"852", 852.0},
  {"174", 174.0},
  {"285", 285.0}
};

// Display/LED update
unsigned long lastDisplayUpdate = 0;
bool displayNeedsUpdate = false;
unsigned long lastLEDUpdate = 0;
unsigned long lastEnc1Change = 0;
unsigned long lastEnc2Change = 0;

// Audio
float phase1 = 0, phase2 = 0, phase3 = 0;
const float sampleRate = 40000.0;
float filterOutput = 128.0;
const float FILTER_CUTOFF = 0.3;

float noteToFreq(float baseFreq, float semitoneOffset) {
  return baseFreq * pow(2.0, semitoneOffset / 12.0);
}

void drawText3Char(const char* text) {
  display.clearDisplay();
  display.setTextSize(3);
  display.setTextColor(SSD1306_WHITE);
  
  display.setCursor(16, 96);
  display.print(text);
  
  display.display();
}

void drawDetune() {
  char buffer[4];
  int detune = (int)(detuneAmount);
  
  if(detune >= 0) {
    if(detune < 10) {
      sprintf(buffer, "+0%d", detune);
    } else {
      sprintf(buffer, "+%d", detune);
    }
  } else {
    if(detune > -10) {
      sprintf(buffer, "-0%d", abs(detune));
    } else {
      sprintf(buffer, "%d", detune);
    }
  }
  
  drawText3Char(buffer);
}

void drawFrequency() {
  drawText3Char(frequencies[currentFreqIndex].name);
}

void updateDisplay() {
  if(millis() - lastEnc1Change < 2000) {
    drawDetune();
  } else if(millis() - lastEnc2Change < 2000) {
    drawFrequency();
  } else {
    drawFrequency();
  }
}

void updateLEDs() {
  int brightness1 = constrain((int)(ledEnvelope1 * 255), 50, 255);
  analogWrite(LED1_PIN, brightness1);
  
  int brightness2 = constrain((int)(ledEnvelope2 * 255), 50, 255);
  analogWrite(LED2_PIN, brightness2);
}

void readEncoders() {
  // Encoder 1 - Detune
  int enc1CLK = digitalRead(ENC1_CLK);
  if (enc1CLK != enc1LastCLK) {
    if (digitalRead(ENC1_DT) != enc1CLK) {
      detuneAmount += 1.0;
      if(detuneAmount > 50.0) detuneAmount = 50.0;
    } else {
      detuneAmount -= 1.0;
      if(detuneAmount < -50.0) detuneAmount = -50.0;
    }
    lastEnc1Change = millis();
    displayNeedsUpdate = true;
  }
  enc1LastCLK = enc1CLK;
  
  // Encoder 2 - Frequency
  int enc2CLK = digitalRead(ENC2_CLK);
  if (enc2CLK != enc2LastCLK) {
    if (digitalRead(ENC2_DT) != enc2CLK) {
      currentFreqIndex++;
      if(currentFreqIndex > 8) currentFreqIndex = 0;
    } else {
      currentFreqIndex--;
      if(currentFreqIndex < 0) currentFreqIndex = 8;
    }
    lastEnc2Change = millis();
    displayNeedsUpdate = true;
  }
  enc2LastCLK = enc2CLK;
  
  // Encoder 1 Button - Reset detune
  static bool enc1LastState = HIGH;
  bool enc1State = digitalRead(ENC1_SW);
  if(enc1State == LOW && enc1LastState == HIGH) {
    detuneAmount = DEFAULT_DETUNE;
    lastEnc1Change = millis();
    displayNeedsUpdate = true;
    Serial.println("Detune reset to 0");
    delay(10);
  }
  enc1LastState = enc1State;
  
  // Encoder 2 Button - Reset to 528 Hz
  static bool enc2LastState = HIGH;
  bool enc2State = digitalRead(ENC2_SW);
  if(enc2State == LOW && enc2LastState == HIGH) {
    currentFreqIndex = 0;
    lastEnc2Change = millis();
    displayNeedsUpdate = true;
    Serial.println("Reset to 528 Hz");
    delay(10);
  }
  enc2LastState = enc2State;
}

void generateAudio() {
  float baseFreq = frequencies[currentFreqIndex].freq;
  
  // Convert detune cents to frequency ratio
  float detuneCents = detuneAmount / 100.0;
  
  // Update LFOs (Low Frequency Oscillators)
  // LFO 1: 0.08 Hz (12.5 second cycle) - for voice 2 amplitude
  float lfo1Rate = 0.08;
  lfoPhase1 += (lfo1Rate * 2.0 * PI) / sampleRate;
  if (lfoPhase1 >= 2.0 * PI) lfoPhase1 -= 2.0 * PI;
  float lfo1 = (sin(lfoPhase1) + 1.0) / 2.0;
  
  // LFO 2: 0.13 Hz (7.7 second cycle) - for voice 3 amplitude
  float lfo2Rate = 0.13;
  lfoPhase2 += (lfo2Rate * 2.0 * PI) / sampleRate;
  if (lfoPhase2 >= 2.0 * PI) lfoPhase2 -= 2.0 * PI;
  float lfo2 = (sin(lfoPhase2) + 1.0) / 2.0;
  
  // LFO 3: 0.05 Hz (20 second cycle) - for subtle vibrato
  float lfo3Rate = 0.05;
  lfoPhase3 += (lfo3Rate * 2.0 * PI) / sampleRate;
  if (lfoPhase3 >= 2.0 * PI) lfoPhase3 -= 2.0 * PI;
  float lfo3 = sin(lfoPhase3) * 0.002;
  
  // Three sine waves - healing frequency stays pure
  float freq1 = baseFreq;
  float freq2 = noteToFreq(baseFreq, -24 + detuneCents + lfo3);
  float freq3 = noteToFreq(baseFreq, 7 - detuneCents - lfo3);
  
  // Calculate phase increments
  float phaseInc1 = (freq1 * 2.0 * PI) / sampleRate;
  float phaseInc2 = (freq2 * 2.0 * PI) / sampleRate;
  float phaseInc3 = (freq3 * 2.0 * PI) / sampleRate;
  
  // Update phases
  phase1 += phaseInc1;
  if (phase1 >= 2.0 * PI) phase1 -= 2.0 * PI;
  
  phase2 += phaseInc2;
  if (phase2 >= 2.0 * PI) phase2 -= 2.0 * PI;
  
  phase3 += phaseInc3;
  if (phase3 >= 2.0 * PI) phase3 -= 2.0 * PI;
  
  // Generate sine waves
  float osc1 = sin(phase1);
  
  // Modulate amplitude of harmonics for breathing effect
  float amp2 = 0.7 + (lfo1 * 0.3);
  float amp3 = 0.7 + (lfo2 * 0.3);
  
  float osc2 = sin(phase2) * amp2;
  float osc3 = sin(phase3) * amp3;
  
  // Mix
  float mixed = (osc1 + osc2 + osc3) / 3.0;
  
  // Update LED envelopes
  ledEnvelope1 = amp2;
  ledEnvelope2 = amp3;
  
  // Soft clip
  if (mixed > 0.95) mixed = 0.95;
  if (mixed < -0.95) mixed = -0.95;
  
  // Filter and output
  float targetOutput = 128.0 + (127.0 * mixed);
  filterOutput = filterOutput + FILTER_CUTOFF * (targetOutput - filterOutput);
  
  dacWrite(AUDIO_OUT, (int)filterOutput);
  
  delayMicroseconds(25);
}

void setup() {
  Serial.begin(115200);
  Serial.println("=== HEALING DRONE SYNTH ===");
  
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, SCREEN_ADDRESS);
  display.setRotation(1);
  
  pinMode(ENC1_CLK, INPUT_PULLUP);
  pinMode(ENC1_DT, INPUT_PULLUP);
  pinMode(ENC1_SW, INPUT_PULLUP);
  pinMode(ENC2_CLK, INPUT_PULLUP);
  pinMode(ENC2_DT, INPUT_PULLUP);
  pinMode(ENC2_SW, INPUT_PULLUP);
  pinMode(LED1_PIN, OUTPUT);
  pinMode(LED2_PIN, OUTPUT);
  
  enc1LastCLK = digitalRead(ENC1_CLK);
  enc2LastCLK = digitalRead(ENC2_CLK);
  
  updateDisplay();
  
  Serial.println("Ready!");
  Serial.print("Starting frequency: ");
  Serial.println(frequencies[currentFreqIndex].name);
}

void loop() {
  static int audioCounter = 0;
  
  generateAudio();
  
  audioCounter++;
  if(audioCounter >= 10) {
    audioCounter = 0;
    readEncoders();
    
    if(displayNeedsUpdate && (millis() - lastDisplayUpdate > 100)) {
      updateDisplay();
      displayNeedsUpdate = false;
      lastDisplayUpdate = millis();
    }
    
    if(millis() - lastLEDUpdate > 20) {
      updateLEDs();
      lastLEDUpdate = millis();
    }
  }
}