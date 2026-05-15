import os
from markdown_pdf import Section, MarkdownPdf

def build_pdf():
    files = [
        "gmail_agent_course.md",  # The Intro
        "ch1_main.md",
        "ch2_brain.md",
        "ch3_hands_a.md",
        "ch4_hands_b.md",
        "ch5_memory.md",
        "ch6_testing.md",
        "ch7_history.md"
    ]
    
    combined_content = ""
    for f_name in files:
        if os.path.exists(f_name):
            with open(f_name, "r", encoding="utf-8") as f:
                combined_content += f.read() + "\n\n---\n\n"
        else:
            print(f"Warning: {f_name} not found.")

    # Save the combined markdown just in case the user wants it
    with open("gmail_agent_deep_dive.md", "w", encoding="utf-8") as f:
        f.write(combined_content)
        
    print("Generating PDF...")
    pdf = MarkdownPdf(toc_level=2)
    pdf.add_section(Section(combined_content))
    pdf.save("gmail_agent_deep_dive.pdf")
    print("PDF generated successfully: gmail_agent_deep_dive.pdf")

if __name__ == "__main__":
    build_pdf()
