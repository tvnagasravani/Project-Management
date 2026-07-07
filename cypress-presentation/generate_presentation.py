import os
import urllib.request
import ssl
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# 1. Download Required Images
IMAGES_TO_DOWNLOAD = {
    "npm_trend.jpg": "https://testgrid.io/blog/wp-content/uploads/2024/04/NPM-trend-for-Cypress.jpg",
    "architecture.jpg": "https://testgrid.io/blog/wp-content/uploads/2024/04/image2.jpg",
    "test_runner.jpg": "https://testgrid.io/blog/wp-content/uploads/2024/04/image3.jpg",
    "hooks_sequence.jpg": "https://testgrid.io/blog/wp-content/uploads/2024/04/Cypress-hooks-before-beforeEach-after-and-afterEach.jpg",
    "folder_structure.jpg": "https://testgrid.io/blog/wp-content/uploads/2024/04/Folder-structure-of-Cypress.jpg",
    "cloud_execution.png": "https://testgrid.io/blog/wp-content/uploads/2025/01/cypress-Execute-Test-Cases-In-Multiple-Browsers.png"
}

def download_images():
    print("Downloading presentation images...")
    context = ssl._create_unverified_context()
    os.makedirs("temp_images", exist_ok=True)
    
    for filename, url in IMAGES_TO_DOWNLOAD.items():
        filepath = os.path.join("temp_images", filename)
        if not os.path.exists(filepath):
            try:
                req = urllib.request.Request(
                    url, 
                    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
                )
                with urllib.request.urlopen(req, context=context) as response, open(filepath, 'wb') as out_file:
                    out_file.write(response.read())
                print(f"Downloaded {filename} successfully.")
            except Exception as e:
                print(f"Failed to download {filename}: {e}")
        else:
            print(f"{filename} already exists.")

# 2. Setup colors and styles
BG_COLOR = RGBColor(12, 10, 21)        # #0c0a15 (Deep Space Dark)
CARD_BG = RGBColor(22, 18, 42)         # #16122a (Purple Glass Card)
TEXT_WHITE = RGBColor(248, 250, 252)   # #f8fafc
TEXT_MUTED = RGBColor(148, 163, 184)   # #94a3b8
TEAL = RGBColor(0, 255, 208)           # #00ffd0
PURPLE = RGBColor(155, 81, 224)        # #9b51e0
CODE_BG = RGBColor(21, 17, 40)         # #151128

def set_slide_background(slide):
    # Create background rectangle
    background = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5)
    )
    background.fill.solid()
    background.fill.fore_color.rgb = BG_COLOR
    background.line.fill.background() # No border

def add_header(slide, category, title):
    # Category text box
    cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.4))
    cat_tf = cat_box.text_frame
    cat_tf.word_wrap = True
    p_cat = cat_tf.paragraphs[0]
    p_cat.text = category.upper()
    p_cat.font.name = "Arial"
    p_cat.font.size = Pt(10)
    p_cat.font.bold = True
    p_cat.font.color.rgb = TEAL
    
    # Title text box
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.8))
    title_tf = title_box.text_frame
    title_tf.word_wrap = True
    p_title = title_tf.paragraphs[0]
    p_title.text = title
    p_title.font.name = "Arial"
    p_title.font.size = Pt(28)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_WHITE

def add_text_box(slide, text, left, top, width, height, font_size=14, color=TEXT_MUTED, is_bullet=True):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    
    lines = text.strip().split('\n')
    for idx, line in enumerate(lines):
        p = tf.add_paragraph() if idx > 0 else tf.paragraphs[0]
        p.text = line.strip()
        p.font.name = "Arial"
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        if is_bullet:
            p.level = 0
            p.space_after = Pt(8)
        else:
            p.space_after = Pt(4)
    return box

def add_code_box(slide, code_text, filename, left, top, width, height):
    # Background card for code block
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = CODE_BG
    card.line.color.rgb = RGBColor(40, 30, 70)
    
    # Text box for code header (filename)
    header_box = slide.shapes.add_textbox(left + Inches(0.1), top + Inches(0.05), width - Inches(0.2), Inches(0.35))
    htf = header_box.text_frame
    hp = htf.paragraphs[0]
    hp.text = filename
    hp.font.name = "Courier New"
    hp.font.size = Pt(10)
    hp.font.bold = True
    hp.font.color.rgb = TEAL
    
    # Text box for code body
    body_box = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.4), width - Inches(0.3), height - Inches(0.55))
    btf = body_box.text_frame
    btf.word_wrap = True
    
    # Simple line-by-line render
    lines = code_text.split('\n')
    for idx, line in enumerate(lines):
        p = btf.add_paragraph() if idx > 0 else btf.paragraphs[0]
        p.text = line
        p.font.name = "Courier New"
        p.font.size = Pt(9)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(0)

# Main pptx generation
def generate_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # Blank Slide Layout
    
    # ----------------------------------------------------
    # SLIDE 1: Title Slide
    # ----------------------------------------------------
    slide1 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide1)
    
    # Large title block
    title_box = slide1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(2.2))
    tf1 = title_box.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "Cypress Test Automation"
    p1.alignment = PP_ALIGN.CENTER
    p1.font.name = "Arial"
    p1.font.size = Pt(54)
    p1.font.bold = True
    p1.font.color.rgb = TEAL
    
    p2 = tf1.add_paragraph()
    p2.text = "Core Theory & Live E2E Implementation Project"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.name = "Arial"
    p2.font.size = Pt(22)
    p2.font.color.rgb = TEXT_WHITE
    p2.space_before = Pt(15)
    
    # Presenter Meta Box
    meta_box = slide1.shapes.add_textbox(Inches(1.0), Inches(4.5), Inches(11.3), Inches(1.5))
    mtf = meta_box.text_frame
    mp = mtf.paragraphs[0]
    mp.text = "Part 1: Theoretical Foundations  |  Part 2: E2E Implementation Walkthrough"
    mp.alignment = PP_ALIGN.CENTER
    mp.font.name = "Arial"
    mp.font.size = Pt(14)
    mp.font.color.rgb = TEXT_MUTED
    
    # ====================================================
    # PART 1: THEORETICAL FOUNDATIONS
    # ====================================================
    
    # ----------------------------------------------------
    # SLIDE 2: What is Cypress
    # ----------------------------------------------------
    slide2 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide2)
    add_header(slide2, "Part 1: Theoretical Foundations", "What is Cypress?")
    
    bullets = (
        "• Native JS Execution: Built natively for JavaScript and TypeScript, executing directly inside the browser environment.\n"
        "• Complete Framework: Not a simple library wrapper. Out of the box it handles assertions, mock APIs, and page states.\n"
        "• Node.js Backend: Runs in a double loop. Node processes handle OS actions (directory seeding, file reading) while the runner acts on elements.\n"
        "• Standard BDD Style: Inherits the popular Mocha syntax blocks (describe, it) and chainable Chai assertion syntax."
    )
    add_text_box(slide2, bullets, Inches(0.8), Inches(1.8), Inches(6.0), Inches(4.8), font_size=15, is_bullet=False)
    
    # Insert npm_trend image
    img_path = os.path.join("temp_images", "npm_trend.jpg")
    if os.path.exists(img_path):
        slide2.shapes.add_picture(img_path, Inches(7.2), Inches(1.8), Inches(5.2), Inches(3.8))
        caption_box = slide2.shapes.add_textbox(Inches(7.2), Inches(5.7), Inches(5.2), Inches(0.4))
        caption_box.text_frame.paragraphs[0].text = "Cypress is the modern standard for front-end automation testing."
        caption_box.text_frame.paragraphs[0].font.size = Pt(9)
        caption_box.text_frame.paragraphs[0].font.color.rgb = TEXT_MUTED
        caption_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # ----------------------------------------------------
    # SLIDE 3: Cypress vs Selenium Architecture
    # ----------------------------------------------------
    slide3 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide3)
    add_header(slide3, "Part 1: Theoretical Foundations", "Architecture: Cypress vs Selenium")
    
    arch_bullets = (
        "• Legacy WebDriver Model: Selenium sends JSON requests over HTTP through driver binaries (ChromeDriver) to the browser. This loop causes network lag and timing errors.\n"
        "• WebDriver-Free Model: Cypress executes its commands in the same execution thread as the application code itself, enabling synchronous DOM queries.\n"
        "• Real-Time WebSockets: Uses Node.js servers and full-duplex WebSocket connections to communicate back-and-forth between the runner and the browser instantly.\n"
        "• Browser Native: Direct access to window, DOM, cookies, and local storage without intermediate serialization."
    )
    add_text_box(slide3, arch_bullets, Inches(0.8), Inches(1.8), Inches(6.0), Inches(4.8), font_size=14, is_bullet=False)
    
    # Insert architecture image
    img_path = os.path.join("temp_images", "architecture.jpg")
    if os.path.exists(img_path):
        slide3.shapes.add_picture(img_path, Inches(7.2), Inches(1.8), Inches(5.2), Inches(3.8))
        caption_box = slide3.shapes.add_textbox(Inches(7.2), Inches(5.7), Inches(5.2), Inches(0.4))
        caption_box.text_frame.paragraphs[0].text = "Cypress executes within the browser, eliminating network hops."
        caption_box.text_frame.paragraphs[0].font.size = Pt(9)
        caption_box.text_frame.paragraphs[0].font.color.rgb = TEXT_MUTED
        caption_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # ----------------------------------------------------
    # SLIDE 4: How Test Execution Works
    # ----------------------------------------------------
    slide4 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide4)
    add_header(slide4, "Part 1: Theoretical Foundations", "How Test Execution Works")
    
    exec_bullets = (
        "• Script Translation: Cypress reads JS test scripts and executes them inside an iframe alongside the target application.\n"
        "• Proxy Server Interception: An internal proxy server intercepts and handles all HTTP requests, facilitating network stubbing and XHR mock tests.\n"
        "• Interactive GUI Runner: Visual test runner dashboard allows developers to hover over execution lines to perform visual debugging and time travel.\n"
        "• Event Tracing: Collects logs, DOM states, console messages, and takes snapshots upon test exceptions dynamically."
    )
    add_text_box(slide4, exec_bullets, Inches(0.8), Inches(1.8), Inches(6.0), Inches(4.8), font_size=14, is_bullet=False)
    
    # Insert test_runner image
    img_path = os.path.join("temp_images", "test_runner.jpg")
    if os.path.exists(img_path):
        slide4.shapes.add_picture(img_path, Inches(7.2), Inches(1.8), Inches(5.2), Inches(3.8))
        caption_box = slide4.shapes.add_textbox(Inches(7.2), Inches(5.7), Inches(5.2), Inches(0.4))
        caption_box.text_frame.paragraphs[0].text = "Interactive visual interface displaying execution logs and step snapshots."
        caption_box.text_frame.paragraphs[0].font.size = Pt(9)
        caption_box.text_frame.paragraphs[0].font.color.rgb = TEXT_MUTED
        caption_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # ----------------------------------------------------
    # SLIDE 5: Test Lifecycle & Auto-Waiting
    # ----------------------------------------------------
    slide5 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide5)
    add_header(slide5, "Part 1: Theoretical Foundations", "Test Lifecycle & Auto-Waiting")
    
    lifecycle_bullets = (
        "• Test Lifecycles: Mocha hooks structure the stages: before(), beforeEach(), afterEach(), after() to isolate test states.\n"
        "• Auto-Waiting Mechanics: Cypress automatically queries element properties and waits for DOM attachment prior to taking actions (like clicks).\n"
        "• Dynamic Assertion Retries: Chains like .should() automatically run on loop (default: 4 seconds) until the condition is met.\n"
        "• Flakiness Prevention: Eliminates bad code habits like static waits (cy.wait(5000)) by listening directly to DOM and XHR event hooks."
    )
    add_text_box(slide5, lifecycle_bullets, Inches(0.8), Inches(1.8), Inches(6.0), Inches(4.8), font_size=14, is_bullet=False)
    
    # Insert hooks_sequence image
    img_path = os.path.join("temp_images", "hooks_sequence.jpg")
    if os.path.exists(img_path):
        slide5.shapes.add_picture(img_path, Inches(7.2), Inches(1.8), Inches(5.2), Inches(4.0))

    # ====================================================
    # PART 2: PRACTICAL E2E IMPLEMENTATION
    # ====================================================

    # ----------------------------------------------------
    # SLIDE 6: Demo Strategy
    # ----------------------------------------------------
    slide6 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide6)
    add_header(slide6, "Part 2: E2E Implementation", "Demo Strategy: Sauce Demo Flow")
    
    strategy_text = (
        "To demonstrate automation theory, we implement a professional E2E project on Sauce Demo:\n\n"
        "• Login Tests: Validating login using external fixtures and testing error validation.\n"
        "• Product Catalog: Adding items, asserting cart badges update instantly.\n"
        "• Checkout Pipeline: Filling form fields, submitting, and checking success confirmation.\n"
        "• Session Clear: Triggering logout and confirming redirection back to the sign-in form."
    )
    add_text_box(slide6, strategy_text, Inches(0.8), Inches(1.8), Inches(6.0), Inches(4.8), font_size=14, is_bullet=False)
    
    # Create manual user flow chart using shapes
    # Shape 1
    s1 = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(1.8), Inches(4.5), Inches(0.8))
    s1.fill.solid()
    s1.fill.fore_color.rgb = PURPLE
    s1.text = "1. Authenticate (Fixture Data)"
    # Shape 2
    s2 = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(3.0), Inches(4.5), Inches(0.8))
    s2.fill.solid()
    s2.fill.fore_color.rgb = CODE_BG
    s2.line.color.rgb = TEAL
    s2.text = "2. Catalog interaction & Badge Verify"
    # Shape 3
    s3 = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(4.2), Inches(4.5), Inches(0.8))
    s3.fill.solid()
    s3.fill.fore_color.rgb = CODE_BG
    s3.line.color.rgb = TEXT_MUTED
    s3.text = "3. Checkout Form Fill & Finish"
    # Shape 4
    s4 = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.5), Inches(5.4), Inches(4.5), Inches(0.8))
    s4.fill.solid()
    s4.fill.fore_color.rgb = RGBColor(255, 42, 133)
    s4.text = "4. Logout & Sign-In Redirect Verify"

    # ----------------------------------------------------
    # SLIDE 7: Project Folder Structure
    # ----------------------------------------------------
    slide7 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide7)
    add_header(slide7, "Part 2: E2E Implementation", "Professional Project Directory")
    
    structure_text = (
        "Cura-Cypress-Project/\n"
        "  ├── cypress/\n"
        "  │    ├── e2e/              # actual test script specs\n"
        "  │    │    ├── login.cy.js\n"
        "  │    │    ├── addToCart.cy.js\n"
        "  │    │    ├── checkout.cy.js\n"
        "  │    │    └── logout.cy.js\n"
        "  │    ├── fixtures/         # static external test data\n"
        "  │    │    └── users.json\n"
        "  │    └── support/          # custom helper libraries\n"
        "  │         ├── commands.js\n"
        "  │         └── e2e.js\n"
        "  ├── cypress.config.js       # configurations (baseUrl)\n"
        "  └── package.json            # npm package dependencies"
    )
    add_code_box(slide7, structure_text, "Project Directory Tree", Inches(0.8), Inches(1.8), Inches(5.8), Inches(4.8))
    
    # Insert folder_structure image
    img_path = os.path.join("temp_images", "folder_structure.jpg")
    if os.path.exists(img_path):
        slide7.shapes.add_picture(img_path, Inches(7.0), Inches(1.8), Inches(5.5), Inches(4.2))

    # ----------------------------------------------------
    # SLIDE 8: Data Isolation & Custom Commands
    # ----------------------------------------------------
    slide8 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide8)
    add_header(slide8, "Part 2: E2E Implementation", "Data Isolation & Custom Commands")
    
    json_text = (
        "{\n"
        '  "username": "standard_user",\n'
        '  "password": "secret_sauce"\n'
        "}"
    )
    add_code_box(slide8, json_text, "cypress/fixtures/users.json", Inches(0.8), Inches(1.8), Inches(5.5), Inches(2.0))
    
    cmd_text = (
        "Cypress.Commands.add('login', (username, password) => {\n"
        "  cy.visit('https://www.saucedemo.com/')\n"
        "  cy.get('#user-name').type(username)\n"
        "  cy.get('#password').type(password)\n"
        "  cy.get('#login-button').click()\n"
        "})\n"
        "\n"
        "// support/e2e.js imports commands.js"
    )
    add_code_box(slide8, cmd_text, "cypress/support/commands.js", Inches(0.8), Inches(4.0), Inches(5.5), Inches(2.8))
    
    explain_text = (
        "• Data Separation: Credentials live in fixtures/users.json. Changes inside JSON apply globally without editing test scripts.\n"
        "• Reusable Commands: Instead of copy-pasting login inputs inside every spec file, we register cy.login() inside support/commands.js.\n"
        "• Global Availability: Reusable hooks run before E2E specs load via supports/e2e.js automatically.\n"
        "• Code Cleanliness: Shortens files and makes them readable."
    )
    add_text_box(slide8, explain_text, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.8), font_size=14, is_bullet=False)

    # ----------------------------------------------------
    # SLIDE 9: login.cy.js & addToCart.cy.js
    # ----------------------------------------------------
    slide9 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide9)
    add_header(slide9, "Part 2: E2E Implementation", "login.cy.js & addToCart.cy.js")
    
    login_code = (
        "describe('Login Tests', () => {\n"
        "  it('Valid Login', () => {\n"
        "    cy.fixture('users').then((user) => {\n"
        "      cy.login(user.username, user.password)\n"
        "      cy.contains('Products').should('be.visible')\n"
        "    })\n"
        "  })\n"
        "  it('Invalid Login', () => {\n"
        "    cy.visit('/') // relative paths\n"
        "    cy.get('#user-name').type('wrong_user')\n"
        "    cy.get('#password').type('wrong_pass')\n"
        "    cy.get('#login-button').click()\n"
        "    cy.contains('Epic sadface').should('be.visible')\n"
        "  })\n"
        "})"
    )
    add_code_box(slide9, login_code, "cypress/e2e/login.cy.js", Inches(0.8), Inches(1.8), Inches(5.5), Inches(4.8))
    
    cart_code = (
        "describe('Add Product To Cart', () => {\n"
        "  beforeEach(() => {\n"
        "    cy.fixture('users').then((user) => {\n"
        "      cy.login(user.username, user.password)\n"
        "    })\n"
        "  })\n"
        "\n"
        "  it('Add Backpack To Cart', () => {\n"
        "    cy.contains('Add to cart').first().click()\n"
        "    cy.get('.shopping_cart_badge')\n"
        "      .should('contain', '1')\n"
        "  })\n"
        "})"
    )
    add_code_box(slide9, cart_code, "cypress/e2e/addToCart.cy.js", Inches(7.0), Inches(1.8), Inches(5.5), Inches(4.8))

    # ----------------------------------------------------
    # SLIDE 10: checkout.cy.js & logout.cy.js
    # ----------------------------------------------------
    slide10 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide10)
    add_header(slide10, "Part 2: E2E Implementation", "checkout.cy.js & logout.cy.js")
    
    checkout_code = (
        "describe('Checkout Process', () => {\n"
        "  beforeEach(() => {\n"
        "    cy.fixture('users').then((u) => { cy.login(u.username, u.password) })\n"
        "  })\n"
        "  it('Complete Checkout', () => {\n"
        "    cy.contains('Add to cart').first().click()\n"
        "    cy.get('.shopping_cart_link').click()\n"
        "    cy.get('#checkout').click()\n"
        "    cy.get('#first-name').type('John')\n"
        "    cy.get('#last-name').type('Doe')\n"
        "    cy.get('#postal-code').type('500001')\n"
        "    cy.get('#continue').click()\n"
        "    cy.get('#finish').click()\n"
        "    cy.contains('Thank you for your order!')\n"
        "      .should('be.visible')\n"
        "  })\n"
        "})"
    )
    add_code_box(slide10, checkout_code, "cypress/e2e/checkout.cy.js", Inches(0.8), Inches(1.8), Inches(5.5), Inches(4.8))
    
    logout_code = (
        "describe('Logout Test', () => {\n"
        "  beforeEach(() => {\n"
        "    cy.fixture('users').then((u) => { cy.login(u.username, u.password) })\n"
        "  })\n"
        "  it('Logout Successfully', () => {\n"
        "    cy.get('#react-burger-menu-btn').click()\n"
        "    cy.get('#logout_sidebar_link').click()\n"
        "    cy.get('#login-button').should('be.visible')\n"
        "  })\n"
        "})"
    )
    add_code_box(slide10, logout_code, "cypress/e2e/logout.cy.js", Inches(7.0), Inches(1.8), Inches(5.5), Inches(4.8))

    # ----------------------------------------------------
    # SLIDE 11: Execution - Local vs Cloud
    # ----------------------------------------------------
    slide11 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide11)
    add_header(slide11, "Part 2: E2E Implementation", "Local Execution & Cloud Scaling")
    
    exec_text = (
        "• Local Headed Execution:\n"
        "  Command: npx cypress open\n"
        "  Launches interactive GUI to run specific spec files and visually debug steps.\n"
        "• Local Headless Run:\n"
        "  Command: npx cypress run\n"
        "  Runs background tests without GUI. Perfect for fast loops and CI/CD pipelines.\n"
        "• Scaling with Cloud Grid (TestGrid):\n"
        "  Enables parallel execution on multiple browser/version combinations concurrently, eliminating local infrastructure demands."
    )
    add_text_box(slide11, exec_text, Inches(0.8), Inches(1.8), Inches(6.0), Inches(4.8), font_size=14, is_bullet=False)
    
    # Insert cloud_execution image
    img_path = os.path.join("temp_images", "cloud_execution.png")
    if os.path.exists(img_path):
        slide11.shapes.add_picture(img_path, Inches(7.2), Inches(1.8), Inches(5.2), Inches(3.8))
        caption_box = slide11.shapes.add_textbox(Inches(7.2), Inches(5.7), Inches(5.2), Inches(0.4))
        caption_box.text_frame.paragraphs[0].text = "Running Cypress tests concurrently on cloud infrastructure."
        caption_box.text_frame.paragraphs[0].font.size = Pt(9)
        caption_box.text_frame.paragraphs[0].font.color.rgb = TEXT_MUTED
        caption_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # ----------------------------------------------------
    # SLIDE 12: Best Practices & Speaking Script
    # ----------------------------------------------------
    slide12 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide12)
    add_header(slide12, "Best Practices & Demo Outline", "Live Demo Speaking Script")
    
    script_text = (
        "🎙️ SPEAKING SCRIPT FOR LIVE COLLEGE DEMONSTRATION:\n\n"
        "\"Good day examiners. Our test automation project follows Cypress industry best practices:\n\n"
        "1. We isolate state: Test files are held in e2e/, while dynamic variables and authentication credentials live separately in fixtures/users.json.\n\n"
        "2. We maximize code reuse: The login workflow is declared as a custom command in support/commands.js. This lets us run cy.login() in one line in any script.\n\n"
        "3. We focus on test stability: We use Mocha's beforeEach() hooks to load sessions before each run. We avoid hardcoded waits, relying instead on Cypress's auto-retry assertions like should('be.visible') to prevent flaky tests.\n\n"
        "This architectural structure keeps the code clean, readable, easily maintainable, and ready for integration into any pipeline.\""
    )
    add_text_box(slide12, script_text, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2), font_size=13, is_bullet=False, color=TEXT_WHITE)
    
    # Save presentation
    output_filename = "Cypress_Test_Automation_Presentation.pptx"
    prs.save(output_filename)
    print(f"Presentation saved successfully as {output_filename}!")

if __name__ == "__main__":
    download_images()
    generate_pptx()
