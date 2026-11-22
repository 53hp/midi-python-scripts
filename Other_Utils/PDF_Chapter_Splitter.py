import PyPDF2
import re
import os

# Set up file paths
BASE_DIR = '/Users/danoconnor/Desktop/Python/pdfbreak'
OUTPUT_DIR = os.path.join(BASE_DIR, 'split_chapters')

def split_pdf_by_chapters():
    # List PDF files in the directory
    pdf_files = [f for f in os.listdir(BASE_DIR) if f.endswith('.pdf')]
    
    if not pdf_files:
        print("No PDF files found in /Users/danoconnor/Desktop/Python/pdfbreak")
        return
    
    # Print available PDFs
    print("Available PDF files:")
    for i, file in enumerate(pdf_files, 1):
        print(f"{i}. {file}")
    
    # Get user selection
    try:
        selection = int(input("\nEnter the number of the PDF to split: ")) - 1
        if selection < 0 or selection >= len(pdf_files):
            print("Invalid selection!")
            return
    except ValueError:
        print("Please enter a valid number!")
        return
    
    input_pdf_path = os.path.join(BASE_DIR, pdf_files[selection])
    
    # Create output directory if it doesn't exist
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"\nCreated output directory: {OUTPUT_DIR}")
    
    print(f"\nProcessing: {pdf_files[selection]}")
    
    try:
        with open(input_pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            total_pages = len(pdf_reader.pages)
            print(f"Total pages: {total_pages}")
            
            chapters = []
            print("\nSearching for chapters...")
            
            # Go through each page looking for ones that start with "Chapter"
            for page_num in range(total_pages):
                if page_num % 10 == 0:  # Progress update every 10 pages
                    print(f"Scanning page {page_num}/{total_pages}")
                
                page = pdf_reader.pages[page_num]
                text = page.extract_text().strip()  # Get text and remove leading/trailing whitespace
                
                # Check if the page starts with "Chapter" (case insensitive)
                if text.lower().startswith('chapter'):
                    # Find the full chapter title (first line)
                    chapter_title = text.split('\n')[0].strip()
                    chapters.append({
                        'title': chapter_title,
                        'start_page': page_num
                    })
            
            if not chapters:
                print("\nNo chapters found! Please check the PDF format.")
                return
            
            print(f"\nFound {len(chapters)} chapters")
            
            # Set chapter end pages
            for i in range(len(chapters)):
                if i < len(chapters) - 1:
                    chapters[i]['end_page'] = chapters[i + 1]['start_page']
                else:
                    chapters[i]['end_page'] = total_pages
            
            # Create individual chapter PDFs
            print("\nSplitting PDF into chapters...")
            for chapter in chapters:
                pdf_writer = PyPDF2.PdfWriter()
                
                for page_num in range(chapter['start_page'], chapter['end_page']):
                    pdf_writer.add_page(pdf_reader.pages[page_num])
                
                # Create safe filename using just chapter number
                chapter_num = re.search(r'Chapter\s+(\d+)', chapter['title'], re.IGNORECASE)
                if chapter_num:
                    output_filename = f"Chapter_{chapter_num.group(1)}.pdf"
                else:
                    output_filename = f"{chapter['title'].replace(' ', '_')}.pdf"
                
                output_path = os.path.join(OUTPUT_DIR, output_filename)
                
                with open(output_path, 'wb') as output_file:
                    pdf_writer.write(output_file)
                    
                print(f"Created: {output_filename}")
                print(f"Pages: {chapter['start_page']+1} to {chapter['end_page']}")
            
            print(f"\nAll chapters have been saved to: {OUTPUT_DIR}")
    
    except Exception as e:
        print(f"\nError processing PDF: {str(e)}")
        print("Make sure the PDF is not encrypted and is readable.")

if __name__ == "__main__":
    print("PDF Chapter Splitter")
    print("===================")
    split_pdf_by_chapters()