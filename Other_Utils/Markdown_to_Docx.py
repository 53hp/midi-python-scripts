from markdown import Markdown
from docx import Document
from bs4 import BeautifulSoup
import os
from pathlib import Path

def md_to_docx(md_file_path, docx_file_path):
    # Read markdown content
    with open(md_file_path, 'r', encoding='utf-8') as file:
        md_content = file.read()
    
    # Convert markdown to HTML with tables extension
    md = Markdown(extensions=['tables'])
    html_content = md.convert(md_content)
    
    # Parse HTML with BeautifulSoup
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Create a new Word document
    doc = Document()
    
    # Process HTML elements
    for element in soup.children:
        if element.name:  # Skip NavigableString objects
            if element.name == 'table':
                # Handle table
                table = doc.add_table(rows=0, cols=0)
                table.style = 'Table Grid'
                
                # Process table rows
                rows = element.find_all('tr')
                if rows:
                    first_row = rows[0]
                    cols = len(first_row.find_all(['th', 'td']))
                    table.add_column(cols)
                
                for row in rows:
                    cells = row.find_all(['th', 'td'])
                    table_row = table.add_row()
                    for i, cell in enumerate(cells):
                        table_row.cells[i].text = cell.get_text().strip()
                        
                doc.add_paragraph()
                
            elif element.name.startswith('h'):
                level = int(element.name[1])
                doc.add_heading(element.get_text().strip(), level)
            
            elif element.name == 'p':
                doc.add_paragraph(element.get_text().strip())
    
    # Save the document
    doc.save(docx_file_path)

def batch_convert(input_dir, output_dir):
    """
    Convert all .md files in input_dir to .docx files in output_dir
    """
    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Track conversion statistics
    successful = 0
    failed = []
    
    # Process all .md files
    for md_file in Path(input_dir).glob('**/*.md'):
        try:
            # Create equivalent output path
            rel_path = md_file.relative_to(input_dir)
            docx_path = Path(output_dir) / rel_path.with_suffix('.docx')
            
            # Create necessary subdirectories
            docx_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convert file
            md_to_docx(str(md_file), str(docx_path))
            print(f"Converted: {md_file} -> {docx_path}")
            successful += 1
            
        except Exception as e:
            failed.append((str(md_file), str(e)))
            print(f"Failed to convert {md_file}: {e}")
    
    # Print summary
    print("\nConversion Summary:")
    print(f"Successfully converted: {successful} files")
    if failed:
        print(f"Failed to convert: {len(failed)} files")
        print("\nFailed conversions:")
        for file, error in failed:
            print(f"- {file}: {error}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Batch convert Markdown files to DOCX')
    parser.add_argument('input_dir', help='Input directory containing markdown files')
    parser.add_argument('output_dir', help='Output directory for docx files')
    
    args = parser.parse_args()
    
    batch_convert(args.input_dir, args.output_dir)