#!/usr/bin/env python3
"""
Parse the legislative summary text file to extract UH-tracked bills.
Extracts bill number, title, description, UH position, status, and category.
"""

import re
import json
from pathlib import Path


def parse_legislative_summary(file_path):
    """
    Parse summary.txt and extract all bills with metadata.
    
    Returns:
        List of dicts with bill information
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    bills = []
    current_category = None
    
    # Split into sections by looking for bill patterns
    # Pattern: HB/SB followed by number, then versions, then (Act X) or status
    bill_pattern = r'([HS]B\s+\d+(?:\s+[HS]D\d+)*(?:\s+CD\d+)*)\s+\(Act\s+(\d+)\)\s+-\s+RELATING TO (.+?)(?=\n\n|\nIntroduced by:)'
    
    # Find all bills with their context
    lines = content.split('\n')
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        # Check if this is a category header
        if line and not line.startswith('HB') and not line.startswith('SB') and not line.startswith('Introduced'):
            # Possible category - check if next lines have bills
            if i + 2 < len(lines) and (lines[i+2].startswith('HB') or lines[i+2].startswith('SB')):
                current_category = line
        
        # Check if this is a bill entry
        bill_match = re.match(r'([HS]B\s+\d+(?:\s+[HS]D\d+)*(?:\s+[CH]D\d+)*(?:\s+CD\d+)*)\s+\(Act\s+(\d+)\)\s+-\s+(.+)', line)
        if bill_match:
            bill_number_full = bill_match.group(1).strip()
            act_number = bill_match.group(2).strip()
            title = bill_match.group(3).strip()
            
            # Extract base bill number (e.g., "HB 442" from "HB 442 HD1 SD1 CD1")
            bill_base_match = re.match(r'([HS]B\s+\d+)', bill_number_full)
            bill_number = bill_base_match.group(1) if bill_base_match else bill_number_full
            
            # Look ahead for description, introducer, position, status
            description = []
            introduced_by = None
            uh_position = None
            status = None
            
            j = i + 1
            while j < len(lines) and j < i + 20:  # Look ahead up to 20 lines
                next_line = lines[j].strip()
                
                if next_line.startswith('Introduced by:'):
                    introduced_by = next_line.replace('Introduced by:', '').strip()
                elif next_line.startswith('UH Position:'):
                    uh_position = next_line.replace('UH Position:', '').strip()
                elif next_line.startswith('Status:'):
                    status = next_line.replace('Status:', '').strip()
                elif next_line and not next_line.startswith('HB') and not next_line.startswith('SB'):
                    # Part of description if it's between title and metadata
                    if not introduced_by and not uh_position:
                        description.append(next_line)
                elif next_line.startswith('HB') or next_line.startswith('SB'):
                    # Hit next bill, stop
                    break
                
                j += 1
            
            bills.append({
                'bill_number': bill_number,
                'measure': bill_number_full,
                'act_number': act_number,
                'report_title': title,
                'description': ' '.join(description).strip(),
                'category': current_category,
                'introduced_by': introduced_by,
                'uh_position': uh_position,
                'status': status
            })
            
            i = j - 1  # Skip ahead to where we stopped
        
        i += 1
    
    return bills


def main():
    summary_file = Path(__file__).parent / 'data' / 'legislative_summary.txt'
    output_file = Path(__file__).parent / 'data' / 'uh_bills.json'
    
    print(f"Parsing legislative summary from: {summary_file}")
    
    bills = parse_legislative_summary(summary_file)
    
    print(f"\n✓ Extracted {len(bills)} UH-tracked bills")
    
    # Show summary by category
    categories = {}
    for bill in bills:
        cat = bill['category'] or 'Uncategorized'
        categories[cat] = categories.get(cat, 0) + 1
    
    print(f"\nBills by category:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")
    
    # Show summary by UH position
    positions = {}
    for bill in bills:
        pos = bill['uh_position'] or 'Unknown'
        positions[pos] = positions.get(pos, 0) + 1
    
    print(f"\nBills by UH position:")
    for pos, count in sorted(positions.items()):
        print(f"  {pos}: {count}")
    
    # Save to JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(bills, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Saved to: {output_file}")
    
    # Show first few examples
    print(f"\nFirst 3 bills:")
    for i, bill in enumerate(bills[:3]):
        print(f"\n{i+1}. {bill['bill_number']} → {bill['measure']}")
        print(f"   Act {bill['act_number']}: {bill['report_title']}")
        print(f"   Category: {bill['category']}")
        print(f"   UH Position: {bill['uh_position']}")
        print(f"   Status: {bill['status']}")


if __name__ == '__main__':
    main()
