from flask import Flask, render_template, request, make_response, send_file
import pdfkit
import datetime
import io, csv, zipfile
import os

app = Flask(__name__)

# Detect OS and set path for wkhtmltopdf
if os.name == "nt":  # Windows
    path_wkhtmltopdf = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
else:  # Linux/Mac
    path_wkhtmltopdf = "/usr/bin/wkhtmltopdf"

config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)   # ✅ now at top


def render_pdf(template_name, **kwargs):
    rendered = render_template(template_name, **kwargs)
    pdf = pdfkit.from_string(rendered, False, configuration=config)
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    filename = f"{kwargs.get('name','document')}_{template_name.split('.')[0]}.pdf"
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'
    return response


@app.route("/generate/offer", methods=["POST"])
def generate_offer():
    name = request.form.get("name")
    role = request.form.get("role")
    date = request.form.get("date") or datetime.date.today().strftime("%d-%m-%Y")
    return render_pdf("offer.html", name=name, role=role, date=date)


@app.route("/generate/appointment", methods=["POST"])
def generate_appointment():
    name = request.form.get("name")
    role = request.form.get("role")
    date = request.form.get("date") or datetime.date.today().strftime("%d-%m-%Y")
    return render_pdf("appointment.html", name=name, role=role, date=date)


@app.route("/generate/experience", methods=["POST"])
def generate_experience():
    name = request.form.get("name")
    role = request.form.get("role")
    date = request.form.get("date") or datetime.date.today().strftime("%d-%m-%Y")
    return render_pdf("experience.html", name=name, role=role, date=date)


@app.route("/generate/certificate", methods=["POST"])
def generate_certificate():
    name = request.form.get("name")
    role = request.form.get("role")
    date = request.form.get("date") or datetime.date.today().strftime("%d-%m-%Y")
    return render_pdf("certificate.html", name=name, role=role, date=date)


@app.route("/generate/bulk", methods=["POST"])
def generate_bulk_csv():
    if "file" not in request.files:
        return "No file uploaded", 400

    file = request.files["file"]
    if file.filename == "":
        return "No selected file", 400

    # Get selected template from form
# Get selected doc type from frontend (doc_type in <select>)
    template_type = request.form.get("doc_type", "offer")  # changed from 'template'
    template_map = {
        "offer": "offer.html",
        "appointment": "appointment.html",
        "experience": "experience.html",
        "certificate": "certificate.html"
    }

    # pick correct template
    template_name = template_map.get(template_type)
    if not template_name:
        return "Invalid template selected", 400

    # Read CSV
    csv_data = file.read().decode("utf-8").splitlines()
    reader = csv.DictReader(csv_data)

    # Create an in-memory ZIP
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w") as zip_file:
        for row in reader:
            name = row.get("name", "Unknown")
            role = row.get("role", "Employee")
            date = row.get("date") or datetime.date.today().strftime("%d-%m-%Y")

            # Render with the chosen template
            rendered = render_template(
                template_name,
                name=name,
                role=role,
                date=date
            )

            # Generate PDF bytes
            pdf_bytes = pdfkit.from_string(rendered, False, configuration=config)

            # Save inside ZIP with the correct template prefix
            filename = f"{name}_{template_type}.pdf"
            zip_file.writestr(filename, pdf_bytes)

    zip_buffer.seek(0)

    return send_file(
        zip_buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name=f"bulk_{template_type}_letters.zip"
    )

@app.route('/')
def home():
    return render_template('fetch.html')


if __name__ == "__main__":
    app.run(debug=True)
