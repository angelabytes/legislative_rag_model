#!/usr/bin/env python3
"""
Parse hearing notice HTM files to extract bills, committees, dates, and metadata.
Converts HTM files into structured JSON data.
"""

import re
import json
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
from bs4 import BeautifulSoup


def parse_notice_html(html_content: str, filename: str = None) -> Dict[str, Any]:
    """Parse a hearing notice HTML file and extract structured data."""
    soup = BeautifulSoup(html_content, 'lxml')
    
    notice_data = {
        'filename': filename,
        'date': None,
        'time': None,
        'location': None,
        'committee': None,
        'bills': [],
        'conferees': []
    }
    
    # Extract date, time, and location from table
    for row in soup.find_all('tr'):
        cells = row.find_all('td')
        if len(cells) >= 2:
            label = cells[0].get_text(strip=True)
            value = cells[1].get_text(strip=True)
            
            if 'DATE:' in label:
                notice_data['date'] = value
            elif 'TIME:' in label:
                notice_data['time'] = value
            elif 'PLACE:' in label or 'LOCATION:' in label:
                notice_data['location'] = value
    
    # Extract committee name from title or header
    committee_match = re.search(r'COMMITTEE ON ([A-Z &,]+)', soup.get_text())
    if committee_match:
        notice_data['committee'] = committee_match.group(1).strip()
    
    # If committee not found in content, extract from filename
    # Format: HEARING_HWN_01-28-25_.HTM or CONF_HED_04-21-25_.HTM
    if not notice_data['committee'] and filename:
        filename_match = re.search(r'(?:HEARING|CONF)_([A-Z-]+)_\d', filename)
        if filename_match:
            notice_data['committee'] = filename_match.group(1)
    
    # Extract bills from links in the agenda
    # Look for bill PDF links: http://www.capitol.hawaii.gov/session2025/Bills/HB131_.pdf
    bill_links = soup.find_all('a', href=re.compile(r'/Bills/[SH]B\d+_\.pdf'))
    
    for link in bill_links:
        # Extract bill number from href
        href = link.get('href', '')
        bill_match = re.search(r'/Bills/([SH]B)(\d+)_\.pdf', href)
        if not bill_match:
            continue
            
        bill_type = bill_match.group(1)
        bill_num = bill_match.group(2)
        bill_number = f"{bill_type} {bill_num}"
        
        # Get the parent row to extract description
        row = link.find_parent('tr')
        if row:
            cells = row.find_all('td')
            description = None
            committee_abbr = None
            
            # Middle column typically has "RELATING TO..." description
            if len(cells) >= 2:
                desc_text = cells[1].get_text(strip=True)
                relating_match = re.search(r'RELATING TO ([^.]+)', desc_text, re.IGNORECASE)
                if relating_match:
                    description = f"RELATING TO {relating_match.group(1).strip()}"
                else:
                    # Get first line as description
                    lines = [line.strip() for line in desc_text.split('\n') if line.strip()]
                    if lines:
                        description = lines[0]
            
            # Last column typically has committee abbreviation
            if len(cells) >= 3:
                committee_abbr = cells[2].get_text(strip=True)
            
            notice_data['bills'].append({
                'number': bill_number,
                'description': description,
                'committee': committee_abbr
            })
    
    return notice_data


def parse_all_notices(input_dir: Path, output_file: Path = None) -> List[Dict]:
    """
    Parse all HTM files in a directory and save as JSON.
    
    Args:
        input_dir: Directory containing HTM files
        output_file: Path to save JSON output (default: {input_dir}/parsed_notices.json)
        
    Returns:
        List of parsed hearing data
    """
    input_dir = Path(input_dir)
    
    if output_file is None:
        output_file = input_dir / 'parsed_notices.json'
    
    print(f"\n{'='*80}")
    print(f"Parsing Hearing Notices")
    print(f"{'='*80}")
    print(f"Input directory: {input_dir}")
    print(f"Output file: {output_file}")
    print()
    
    # Find all HTM files
    htm_files = list(input_dir.glob('*.HTM')) + list(input_dir.glob('*.htm'))
    
    if not htm_files:
        print("No HTM files found.")
        return []
    
    print(f"Found {len(htm_files)} HTM files to parse\n")
    
    parsed_notices = []
    successful = 0
    failed = 0
    
    for i, htm_file in enumerate(htm_files, 1):
        print(f"[{i}/{len(htm_files)}] Parsing: {htm_file.name}")
        
        try:
            html_content = htm_file.read_text(encoding='utf-8')
            hearing_data = parse_notice_html(html_content, htm_file.name)
            
            if hearing_data:
                parsed_notices.append(hearing_data)
                bills_count = len(hearing_data['bills'])
                print(f"  ✅ Extracted {bills_count} bill(s)")
                successful += 1
            else:
                print(f"  ⚠️  No bills found in notice")
                
        except Exception as e:
            print(f"  ❌ Error parsing: {e}")
            failed += 1
    
    # Save to JSON
    if parsed_notices:
        output_file.write_text(
            json.dumps(parsed_notices, indent=2, ensure_ascii=False),
            encoding='utf-8'
        )
        print(f"\n✅ Saved {len(parsed_notices)} parsed notices to: {output_file}")
    
    # Summary
    print(f"\n{'='*80}")
    print("PARSING SUMMARY")
    print(f"{'='*80}")
    print(f"Total files: {len(htm_files)}")
    print(f"✅ Parsed successfully: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total bills extracted: {sum(len(n['bills']) for n in parsed_notices)}")
    print(f"{'='*80}\n")
    
    return parsed_notices


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Parse hearing notice HTM files to extract structured data'
    )
    parser.add_argument(
        '--input',
        type=str,
        default='./data/hearing_notices/2025',
        help='Input directory containing HTM files (default: ./data/hearing_notices/2025)'
    )
    parser.add_argument(
        '--output',
        type=str,
        help='Output JSON file (default: {input}/parsed_notices.json)'
    )
    
    args = parser.parse_args()
    
    input_dir = Path(__file__).parent / args.input if not Path(args.input).is_absolute() else Path(args.input)
    output_file = Path(args.output) if args.output else None
    
    parse_all_notices(input_dir, output_file)


if __name__ == '__main__':
    main()
