"""Build small .docx and .pptx files that exercise extract.py. Usage: make_office.py <out dir>

They mirror what Word and PowerPoint write: headings numbered through a style-linked list,
SEQ-field captions, tracked changes, mc:AlternateContent, footnotes, slide order taken
from presentation.xml (not file names), charts, notes and pictures.
"""
import os
import sys
import zipfile

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" ' \
    'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" ' \
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
P = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" ' \
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" ' \
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
REL = 'xmlns="http://schemas.openxmlformats.org/package/2006/relationships"'
CT = '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>'


def para(text, style=None, extra=""):
    ppr = '<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style if style else ""
    return '<w:p>%s<w:r><w:t xml:space="preserve">%s</w:t></w:r>%s</w:p>' % (ppr, text, extra)


def docx(path):
    styles = f'''<w:styles {W}>
      <w:style w:type="paragraph" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
      <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/>
        <w:pPr><w:numPr><w:numId w:val="1"/></w:numPr><w:outlineLvl w:val="0"/></w:pPr></w:style>
      <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/>
        <w:pPr><w:numPr><w:ilvl w:val="1"/><w:numId w:val="1"/></w:numPr><w:outlineLvl w:val="1"/></w:pPr></w:style>
      <w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/></w:style>
      <w:style w:type="paragraph" w:styleId="ListBullet"><w:name w:val="List Bullet"/>
        <w:pPr><w:numPr><w:numId w:val="2"/></w:numPr></w:pPr></w:style>
      <w:style w:type="paragraph" w:styleId="AppendixHeading"><w:name w:val="Appendix Heading"/><w:basedOn w:val="Heading1"/>
        <w:pPr><w:numPr><w:numId w:val="3"/></w:numPr></w:pPr></w:style>
    </w:styles>'''
    numbering = f'''<w:numbering {W}>
      <w:abstractNum w:abstractNumId="0">
        <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1"/><w:pStyle w:val="Heading1"/></w:lvl>
        <w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1.%2"/><w:pStyle w:val="Heading2"/></w:lvl>
      </w:abstractNum>
      <w:abstractNum w:abstractNumId="1">
        <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="&#61623;"/></w:lvl>
      </w:abstractNum>
      <w:abstractNum w:abstractNumId="2">
        <w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="upperLetter"/><w:lvlText w:val="Appendix %1."/></w:lvl>
      </w:abstractNum>
      <w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
      <w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>
      <w:num w:numId="3"><w:abstractNumId w:val="2"/></w:num>
    </w:numbering>'''
    caption = ('<w:p><w:pPr><w:pStyle w:val="Caption"/></w:pPr><w:r><w:t xml:space="preserve">Table </w:t></w:r>'
               '<w:fldSimple w:instr=" SEQ Table \\* ARABIC "><w:r><w:t>4</w:t></w:r></w:fldSimple>'
               '<w:r><w:t xml:space="preserve">.1: Respondents</w:t></w:r></w:p>')
    table = ('<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Section</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Count</w:t></w:r></w:p></w:tc></w:tr>'
             '<w:tr><w:tc><w:p><w:r><w:t>IT-2A | IT-2B</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>118</w:t></w:r></w:p></w:tc></w:tr>'
             '<w:tr><w:tc><w:tcPr><w:gridSpan w:val="2"/></w:tcPr><w:p><w:r><w:t>Total 118</w:t></w:r></w:p></w:tc></w:tr></w:tbl>')
    tracked = ('<w:p><w:r><w:t xml:space="preserve">The sample was </w:t></w:r>'
               '<w:del w:id="1" w:author="x"><w:r><w:delText>120</w:delText></w:r></w:del>'
               '<w:ins w:id="2" w:author="x"><w:r><w:t>118</w:t></w:r></w:ins>'
               '<w:r><w:t xml:space="preserve"> respondents.</w:t></w:r></w:p>')
    textbox = ('<w:p><w:r><mc:AlternateContent><mc:Choice Requires="wps"><w:txbxContent>'
               '<w:p><w:r><w:t>Boxed note</w:t></w:r></w:p></w:txbxContent></mc:Choice>'
               '<mc:Fallback><w:txbxContent><w:p><w:r><w:t>Boxed note</w:t></w:r></w:p></w:txbxContent></mc:Fallback>'
               '</mc:AlternateContent></w:r></w:p>')
    body = "".join([
        para("Introduction", "Heading1"),
        para("Background", "Heading2"),
        para("Enrollment is done on paper.", extra='<w:r><w:footnoteReference w:id="1"/></w:r>'),
        para("Scope and Delimitations", "Heading2"),
        para("Methodology", "Heading1"),
        para("Survey sample", "Heading2"),
        tracked, caption, table,
        para("First bullet", "ListBullet"),
        para("Second bullet", "ListBullet"),
        textbox,
        para("Survey Instrument", "AppendixHeading"),
    ])
    document = f'<w:document {W}><w:body>{body}<w:sectPr/></w:body></w:document>'
    footnotes = (f'<w:footnotes {W}><w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>'
                 '<w:footnote w:id="1"><w:p><w:r><w:t>Registrar office records, 2025.</w:t></w:r></w:p></w:footnote></w:footnotes>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", styles)
        z.writestr("word/numbering.xml", numbering)
        z.writestr("word/footnotes.xml", footnotes)


def sp(text_paras, ph=None, name="Shape"):
    nvpr = '<p:nvPr><p:ph type="%s"/></p:nvPr>' % ph if ph else "<p:nvPr/>"
    paras = "".join('<a:p>%s<a:r><a:t>%s</a:t></a:r></a:p>' % ('<a:pPr lvl="%d"/>' % lvl if lvl else "", t)
                    for t, lvl in text_paras)
    return ('<p:sp><p:nvSpPr><p:cNvPr id="1" name="%s"/><p:cNvSpPr/>%s</p:nvSpPr><p:spPr/>'
            '<p:txBody><a:bodyPr/>%s</p:txBody></p:sp>' % (name, nvpr, paras))


def slide(shapes):
    return f'<p:sld {P}><p:cSld><p:spTree><p:nvGrpSpPr/><p:grpSpPr/>{shapes}</p:spTree></p:cSld></p:sld>'


def pptx(path):
    C = 'xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"'
    table = ('<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="4" name="Table"/><p:cNvGraphicFramePr/><p:nvPr/></p:nvGraphicFramePr>'
             '<a:graphic><a:graphicData><a:tbl>'
             '<a:tr><a:tc><a:txBody><a:p><a:r><a:t>Metric</a:t></a:r></a:p></a:txBody></a:tc><a:tc><a:txBody><a:p><a:r><a:t>Value</a:t></a:r></a:p></a:txBody></a:tc></a:tr>'
             '<a:tr><a:tc><a:txBody><a:p><a:r><a:t>SUS</a:t></a:r></a:p></a:txBody></a:tc><a:tc><a:txBody><a:p><a:r><a:t>84.1</a:t></a:r></a:p></a:txBody></a:tc></a:tr>'
             '</a:tbl></a:graphicData></a:graphic></p:graphicFrame>')
    chart_frame = ('<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="5" name="Chart"/><p:cNvGraphicFramePr/><p:nvPr/></p:nvGraphicFramePr>'
                   f'<a:graphic><a:graphicData><c:chart {C} r:id="rId2"/></a:graphicData></a:graphic></p:graphicFrame>')
    pic = '<p:pic><p:nvPicPr><p:cNvPr id="6" name="Picture 1" descr="Bar chart of SUS scores"/><p:cNvPicPr/><p:nvPr/></p:nvPicPr></p:pic>'
    pic_no_alt = '<p:pic><p:nvPicPr><p:cNvPr id="7" name="Picture 2"/><p:cNvPicPr/><p:nvPr/></p:nvPicPr></p:pic>'
    results = slide(sp([("EnrollEase Results", 0)], "title")
                    + sp([("Enrollment time: 47 to 18 minutes", 0), ("62% faster", 1)], "body")
                    + sp([("7", 0)], "sldNum") + table + chart_frame + pic + pic_no_alt)
    limits = slide(sp([("Limitations", 0)], "title") + sp([("Sandbox payments only", 0)]))
    chart = (f'<c:chartSpace {C} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><c:chart>'
             '<c:title><c:tx><c:rich><a:p><a:r><a:t>Enrollment time</a:t></a:r></a:p></c:rich></c:tx></c:title><c:plotArea><c:barChart>'
             '<c:ser><c:tx><c:strRef><c:strCache><c:pt idx="0"><c:v>Minutes</c:v></c:pt></c:strCache></c:strRef></c:tx>'
             '<c:cat><c:strRef><c:strCache><c:pt idx="1"><c:v>EnrollEase</c:v></c:pt><c:pt idx="0"><c:v>Manual</c:v></c:pt></c:strCache></c:strRef></c:cat>'
             '<c:val><c:numRef><c:numCache><c:formatCode>General</c:formatCode><c:pt idx="0"><c:v>47</c:v></c:pt><c:pt idx="1"><c:v>18</c:v></c:pt></c:numCache></c:numRef></c:val></c:ser>'
             '<c:ser><c:tx><c:v>Satisfied</c:v></c:tx>'
             '<c:cat><c:strRef><c:strCache><c:pt idx="0"><c:v>Manual</c:v></c:pt><c:pt idx="1"><c:v>EnrollEase</c:v></c:pt></c:strCache></c:strRef></c:cat>'
             '<c:val><c:numRef><c:numCache><c:formatCode>0%</c:formatCode><c:pt idx="0"><c:v>0.41</c:v></c:pt><c:pt idx="1"><c:v>0.92</c:v></c:pt></c:numCache></c:numRef></c:val></c:ser>'
             '</c:barChart></c:plotArea></c:chart></c:chartSpace>')
    notes = (f'<p:notes {P}><p:cSld><p:spTree><p:nvGrpSpPr/><p:grpSpPr/>'
             + sp([("slide image", 0)], "sldImg") + sp([("Mention the 118 respondents.", 0)], "body") + sp([("7", 0)], "sldNum")
             + '</p:spTree></p:cSld></p:notes>')
    presentation = (f'<p:presentation {P}><p:sldIdLst><p:sldId id="256" r:id="rId3"/>'
                    '<p:sldId id="257" r:id="rId2"/></p:sldIdLst></p:presentation>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("ppt/presentation.xml", presentation)
        z.writestr("ppt/_rels/presentation.xml.rels",
                   f'<Relationships {REL}><Relationship Id="rId2" Target="slides/slide1.xml"/>'
                   '<Relationship Id="rId3" Target="slides/slide2.xml"/></Relationships>')
        z.writestr("ppt/slides/slide1.xml", limits)
        z.writestr("ppt/slides/slide2.xml", results)
        z.writestr("ppt/slides/_rels/slide2.xml.rels",
                   f'<Relationships {REL}><Relationship Id="rId2" Target="../charts/chart1.xml"/>'
                   '<Relationship Id="rId3" Target="../notesSlides/notesSlide1.xml"/></Relationships>')
        z.writestr("ppt/charts/chart1.xml", chart)
        z.writestr("ppt/notesSlides/notesSlide1.xml", notes)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    docx(os.path.join(out, "thesis.docx"))
    pptx(os.path.join(out, "deck.pptx"))
    print("ok")
