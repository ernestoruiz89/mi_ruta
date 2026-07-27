import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for margin_name, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{margin_name}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_document():
    doc = Document()
    
    # Page Margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # Styles Setup
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Segoe UI'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x33, 0x41, 0x55) # Slate 700
    
    # --- HEADER BANNER / TITLE ---
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_sub = title_p.add_run("SISTEMA EXPERTO DE ORIENTACIÓN VOCACIONAL\n")
    run_sub.font.name = 'Segoe UI'
    run_sub.font.size = Pt(10)
    run_sub.font.bold = True
    run_sub.font.color.rgb = RGBColor(0x25, 0x63, 0xEB) # Primary Blue
    
    run_title = title_p.add_run("Manual de Uso: Gestión de Carreras y Preguntas")
    run_title.font.name = 'Segoe UI Semibold'
    run_title.font.size = Pt(22)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A) # Slate 900
    
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    
    # --- INTRO BOX ---
    intro_table = doc.add_table(rows=1, cols=1)
    intro_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = intro_table.cell(0, 0)
    set_cell_background(cell, "F1F5F9")
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    p_intro = cell.paragraphs[0]
    p_intro.paragraph_format.space_before = Pt(4)
    p_intro.paragraph_format.space_after = Pt(4)
    r_intro = p_intro.add_run("Este documento detalla el procedimiento paso a paso para administrar las carreras profesionales y el cuestionario en la plataforma ")
    r_intro.font.size = Pt(10.5)
    r_bold = p_intro.add_run("Mi Ruta")
    r_bold.bold = True
    r_bold.font.size = Pt(10.5)
    r_end = p_intro.add_run(", e incluye un ejemplo completo para la carrera de Diseño Gráfico.")
    r_end.font.size = Pt(10.5)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    
    # --- SECCIÓN 1 ---
    h1 = doc.add_heading(level=1)
    r_h1 = h1.add_run("1. Guía Paso a Paso para Administradores")
    r_h1.font.name = 'Segoe UI Semibold'
    r_h1.font.size = Pt(16)
    r_h1.font.bold = True
    r_h1.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    
    doc.add_paragraph("Para acceder a estas opciones, debes iniciar sesión con una cuenta que posea el rol de Administrador e ingresar al módulo /administracion.")
    
    # Paso 1.1
    h2 = doc.add_heading(level=2)
    r_h2 = h2.add_run("1.1. Cómo registrar una nueva carrera")
    r_h2.font.size = Pt(13)
    r_h2.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
    
    p = doc.add_paragraph(style='List Number')
    p.add_run("Ingresa a la pestaña ").font.size = Pt(11)
    p.add_run("Carreras").bold = True
    p.add_run(" dentro del panel protegido.")
    
    p = doc.add_paragraph(style='List Number')
    p.add_run("Haz clic en el botón ").font.size = Pt(11)
    p.add_run("+ Agregar carrera").bold = True
    p.add_run(".")
    
    p = doc.add_paragraph(style='List Number')
    p.add_run("Llena los datos del formulario: Nombre, Descripción, Color identificador, Habilidades (una por línea) y Próximos pasos (uno por línea).")
    
    p = doc.add_paragraph(style='List Number')
    p.add_run("Presiona ").font.size = Pt(11)
    p.add_run("Guardar").bold = True
    p.add_run(" y verifica que la carrera quede en estado ").font.size = Pt(11)
    p.add_run("Activa").bold = True
    p.add_run(".")
    
    # Paso 1.2
    h2 = doc.add_heading(level=2)
    r_h2 = h2.add_run("1.2. Cómo crear una pregunta y vincular respuestas")
    r_h2.font.size = Pt(13)
    r_h2.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
    
    p = doc.add_paragraph(style='List Number')
    p.add_run("Selecciona la pestaña ").font.size = Pt(11)
    p.add_run("Preguntas").bold = True
    p.add_run(" y presiona ").font.size = Pt(11)
    p.add_run("+ Agregar pregunta").bold = True
    p.add_run(".")
    
    p = doc.add_paragraph(style='List Number')
    p.add_run("Ingresa el enunciado de la pregunta y selecciona su categoría (").font.size = Pt(11)
    p.add_run("Intereses, Habilidades o Materias favoritas").italic = True
    p.add_run(").")
    
    p = doc.add_paragraph(style='List Number')
    p.add_run("El sistema desplegará automáticamente tarjetas para cada carrera activa. Completa para cada una:")
    
    p_sub = doc.add_paragraph(style='List Bullet')
    p_sub.add_run("Texto de la respuesta: ").bold = True
    p_sub.add_run("La alternativa que elegirá el estudiante.")
    
    p_sub = doc.add_paragraph(style='List Bullet')
    p_sub.add_run("Motivo de afinidad: ").bold = True
    p_sub.add_run("La explicación de por qué esta respuesta demuestra compatibilidad.")
    
    p_sub = doc.add_paragraph(style='List Bullet')
    p_sub.add_run("Puntos: ").bold = True
    p_sub.add_run("La ponderación asignada (ejemplo: 5 puntos).")
    
    p = doc.add_paragraph(style='List Number')
    p.add_run("Asegúrate de llenar al menos dos opciones de respuesta y presiona ").font.size = Pt(11)
    p.add_run("Guardar pregunta").bold = True
    p.add_run(".")
    
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    
    # --- SECCIÓN 2 ---
    h1 = doc.add_heading(level=1)
    r_h1 = h1.add_run("2. Ejemplo Práctico: Carrera 'Diseño Gráfico'")
    r_h1.font.name = 'Segoe UI Semibold'
    r_h1.font.size = Pt(16)
    r_h1.font.bold = True
    r_h1.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    
    doc.add_paragraph("A continuación se presentan los valores exactos para registrar la carrera de Diseño Gráfico en la plataforma:")
    
    # Table for Carrera
    t_carrera = doc.add_table(rows=6, cols=2)
    t_carrera.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    headers = [("Campo", 1.8), ("Valor de Ejemplo", 4.7)]
    for col_idx, (text, width) in enumerate(headers):
        cell = t_carrera.cell(0, col_idx)
        cell.width = Inches(width)
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=120, bottom=120, left=140, right=140)
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10.5)
        
    carrera_data = [
        ("Nombre", "Diseño Gráfico"),
        ("Descripción", "Carrera enfocada en la comunicación visual, conceptualización creativa, identidad de marca, producción editorial y diseño de interfaces digitales atractivas y funcionales."),
        ("Color", "#EC4899 (Color Magenta / Rosa)"),
        ("Habilidades\n(una por línea)", "• Creatividad y composición visual\n• Dominio de tipografía y teoría del color\n• Manejo de herramientas digitales (Figma, Photoshop, Illustrator)\n• Pensamiento conceptual y comunicación de marcas\n• Diseño de interfaz de usuario (UI)"),
        ("Próximos Pasos\n(uno por línea)", "• Crear un portafolio visual con proyectos personales\n• Aprender fundamentos de diseño vectorial y edición de imágenes\n• Explorar tendencias de identidad corporativa y diseño editorial\n• Realizar cursos introductorios de diseño UI/UX")
    ]
    
    for row_idx, (field, val) in enumerate(carrera_data, start=1):
        cell_field = t_carrera.cell(row_idx, 0)
        cell_val = t_carrera.cell(row_idx, 1)
        cell_field.width = Inches(1.8)
        cell_val.width = Inches(4.7)
        
        bg_hex = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        set_cell_background(cell_field, bg_hex)
        set_cell_background(cell_val, bg_hex)
        set_cell_margins(cell_field, top=100, bottom=100, left=140, right=140)
        set_cell_margins(cell_val, top=100, bottom=100, left=140, right=140)
        
        pf = cell_field.paragraphs[0]
        rf = pf.add_run(field)
        rf.bold = True
        rf.font.size = Pt(10)
        
        pv = cell_val.paragraphs[0]
        rv = pv.add_run(val)
        rv.font.size = Pt(10)
        
    doc.add_paragraph().paragraph_format.space_after = Pt(16)
    
    # --- SECCIÓN 3 ---
    h1 = doc.add_heading(level=1)
    r_h1 = h1.add_run("3. Ejemplo Práctico: Pregunta y Opciones de Respuesta")
    r_h1.font.name = 'Segoe UI Semibold'
    r_h1.font.size = Pt(16)
    r_h1.font.bold = True
    r_h1.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    
    # Datos Generales Box
    p_q = doc.add_paragraph()
    r_lbl = p_q.add_run("Enunciado de la Pregunta: ")
    r_lbl.bold = True
    p_q.add_run("¿Qué tipo de actividades o proyectos te entusiasma realizar en tu tiempo libre?\n")
    
    r_cat = p_q.add_run("Categoría Seleccionada: ")
    r_cat.bold = True
    r_cat_val = p_q.add_run("Intereses")
    r_cat_val.italic = True
    
    doc.add_paragraph("A continuación se muestra cómo configurar las respuestas asociadas a cada carrera activa dentro del modal de la pregunta:")
    
    # Cards / Tables for Options
    opciones = [
        {
            "carrera": "Diseño Gráfico",
            "color_hex": "EC4899",
            "texto": "Crear ilustraciones, diseñar piezas visuales, combinar colores y dar formato atractivo a ideas o marcas.",
            "razon": "Demuestra una fuerte inclinación estética, sensibilidad visual y pasión por la comunicación gráfica.",
            "puntos": "5"
        },
        {
            "carrera": "Ingeniería en Sistemas",
            "color_hex": "2563EB",
            "texto": "Desarrollar programas, solucionar fallas lógicas en sistemas informáticos y automatizar tareas complejas con código.",
            "razon": "Refleja un pensamiento abstracto, orientación al análisis técnico y gusto por el desarrollo informático.",
            "puntos": "5"
        },
        {
            "carrera": "Arquitectura",
            "color_hex": "10B981",
            "texto": "Dibujar planos, diseñar espacios tridimensionales y planificar estructuras funcionales para entornos habitables.",
            "razon": "Muestra percepción espacial, apreciación estructural y creatividad aplicada a entornos físicos.",
            "puntos": "5"
        }
    ]
    
    for opt in opciones:
        t_opt = doc.add_table(rows=4, cols=2)
        t_opt.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # Header row
        cell_h = t_opt.cell(0, 0)
        t_opt.cell(0, 1).merge(cell_h)
        set_cell_background(cell_h, opt["color_hex"])
        set_cell_margins(cell_h, top=80, bottom=80, left=140, right=140)
        p = cell_h.paragraphs[0]
        run = p.add_run(f"Carrera: {opt['carrera']}")
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(11)
        
        rows_data = [
            ("Texto de la respuesta", opt["texto"]),
            ("Motivo de afinidad", opt["razon"]),
            ("Puntos asignados", opt["puntos"])
        ]
        
        for idx, (label, val_text) in enumerate(rows_data, start=1):
            c_lbl = t_opt.cell(idx, 0)
            c_val = t_opt.cell(idx, 1)
            c_lbl.width = Inches(1.8)
            c_val.width = Inches(4.7)
            set_cell_background(c_lbl, "F1F5F9")
            set_cell_background(c_val, "FFFFFF")
            set_cell_margins(c_lbl, top=80, bottom=80, left=140, right=140)
            set_cell_margins(c_val, top=80, bottom=80, left=140, right=140)
            
            p1 = c_lbl.paragraphs[0]
            r1 = p1.add_run(label)
            r1.bold = True
            r1.font.size = Pt(10)
            
            p2 = c_val.paragraphs[0]
            r2 = p2.add_run(val_text)
            r2.font.size = Pt(10)
            
        doc.add_paragraph().paragraph_format.space_after = Pt(8)
        
    # --- FOOTER ---
    doc.add_paragraph().paragraph_format.space_after = Pt(16)
    p_foot = doc.add_paragraph()
    p_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_foot = p_foot.add_run("— Documento generado automáticamente para la plataforma Mi Ruta —")
    r_foot.font.size = Pt(9)
    r_foot.font.italic = True
    r_foot.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
    
    output_path = r"C:\Users\Ernesto\Desktop\mi_ruta\docs\Manual_Gestion_Carreras_y_Preguntas.docx"
    doc.save(output_path)
    print(f"Document saved to {output_path}")

if __name__ == "__main__":
    create_document()
