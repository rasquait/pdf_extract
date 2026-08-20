# [2] change .toml for table extract stuff
# [2] prevent table content to be redetected again
# - [2] spatial filtering via bounding boxes, delete blocks with those bounding boxes
# [2] integrate with text so that table gets detected first then the dict

'''
# Transform the list of lists into a standard Markdown table string
        headers = [str(h).strip() if h else "" for h in raw_table_data[0]]
        markdown_str = f"\n| {' | '.join(headers)} |\n"
        markdown_str += f"| {' | '.join(['---'] * len(headers))} |\n"
        
        for row in raw_table_data[1:]:
            cells = [str(c).strip() if c else "" for c in row]
            markdown_str += f"| {' | '.join(cells)} |\n"

'''


def extract_tables(page):
    tables = page.find_tables(
        strategy="lines",
        vertical_strategy="lines",
        horizontal_strategy="lines"
    )
    
    # if not tables or len(tables.tables) == 0:
    #     tables = page.find_tables(strategy="text")
    
    tables_markdown = []
    if tables and tables.tables:
        for table in tables.tables:
            tables_markdown.append({
                "type": 2,
                "bbox": table.bbox,
                "table_markdown": table.to_markdown()
            })
    return tables_markdown
