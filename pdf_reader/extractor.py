from marker.converters.pdf import PdfConverter
from marker.config.parser import ConfigParser
from marker.models import create_model_dict
from marker.output import text_from_rendered
import os

def extract_pages(pages,code):
    config = {
        "page_range": pages,
        "disable_ocr": True,
        "disable_image_extraction": True,
        "paginate_output": True,
        "output_format": "markdown"
    }
    config_parser = ConfigParser(config)

    converter = PdfConverter(config=config_parser.generate_config_dict(),artifact_dict=create_model_dict())
    rendered = converter("reports/"+code+".pdf")
    text, _, images = text_from_rendered(rendered)

    # 输出Markdown格式文本
    output = open("mds/"+code+".md", 'w', encoding='utf-8')
    print(text,file=output)  
    output.close()