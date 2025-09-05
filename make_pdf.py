from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Image as Image

PAGE_WIDTH, PAGE_HEIGHT = A4

def generate_pdf(story):
    filename = f'./sheet.pdf'
    pdf_template = SimpleDocTemplate(filename, pagesize=A4)
    pdf_template.build(story)

def append_image_to_story(image_path, story):
    try:
        img = Image(image_path)
        img_width, img_height = img.wrap(0, 0)
        scale_factor = (PAGE_WIDTH * 0.9) / img_width
        img.drawWidth = img_width * scale_factor
        img.drawHeight = img_height * scale_factor
        story.append(img)
    except Exception as e:
        print(f"Error: {e} - Path: {image_path}")

def load_from_file(filename):
    with open(filename, 'r') as f:
        return f.readlines()

def main():
    img_paths = load_from_file('./img_path.txt')
    story = []
    for img_path in img_paths:
        append_image_to_story(img_path.strip('\n'), story)
    generate_pdf(story)

if __name__ == "__main__":
    main()