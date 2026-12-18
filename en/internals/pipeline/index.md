# Conversion pipeline

## Six stages

1. Read text and apply variables.
2. Split the preamble and chapters.
3. Extract and highlight fenced code.
4. Recursively process semantic blocks.
5. Convert the remaining Markdown.
6. Enhance headings, links, outline, and template.

`parse_chapters()` scans line by line while tracking code fences. Each chapter stores title, summary, slug, and content.

## Code placeholders

Fenced blocks become unique placeholders before Python-Markdown runs. Pygments output and an escaped raw copy are restored after conversion, so code is never reinterpreted as Markdown.

## Recursive semantic blocks

`process_custom_blocks()` handles outer blocks first and recursively runs code extraction plus Markdown inside each block. This allows nested notes and cards containing lists or code.

## Heading enhancement

`enhance_content()` loads the output into BeautifulSoup, assigns unique heading IDs, and uses a level stack to build the directory tree. Site mode then rewrites links against manifest routes before applying its template.

