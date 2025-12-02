import os
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from PIL import Image
import qrcode

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['QR_FOLDER'] = 'static/qr'

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['QR_FOLDER'], exist_ok=True)

# In-memory storage
listings = {}
next_id = 1

@app.route('/')
def home():
    return render_template('home.html', listings=listings)

@app.route('/add', methods=['GET', 'POST'])
def add_listing():
    global next_id
    if request.method == 'POST':
        title = request.form['title']
        location = request.form['location']
        phone = request.form['phone']
        upload_choice = request.form['upload_choice']

        # Handle uploaded image
        if upload_choice == 'upload' and 'image' in request.files:
            image = request.files['image']
            filename = secure_filename(image.filename)
            if filename == '':
                return "❌ لم يتم اختيار أي صورة!"

            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image.save(filepath)

            # Optional: check panorama ratio ~2:1
            with Image.open(filepath) as img:
                w, h = img.size
                ratio = w / h
                if not (1.5 <= ratio <= 2.5):
                    os.remove(filepath)
                    return f"❌ الصورة غير مناسبة: الأبعاد {w}x{h} والنسبة {ratio:.2f}:1"

            image_url = f"uploads/{filename}"

        else:
            # Default panorama if user selects "request"
            image_url = "pano_default.jpg"

        # Generate QR code
        listing_id = next_id
        # Use _external=True to generate full URL
        listing_url = url_for('view_listing', listing_id=listing_id, _external=True)
        qr_img = qrcode.make(listing_url)
        qr_path = f"qr/{listing_id}.png"
        qr_img.save(os.path.join(app.config['QR_FOLDER'], f"{listing_id}.png"))

        # Save listing
        listings[listing_id] = {
            "title": title,
            "location": location,
            "phone": phone,
            "image": image_url,
            "qr": qr_path
        }

        next_id += 1
        return redirect(url_for('view_listing', listing_id=listing_id))

    return render_template('add_listing.html')

@app.route('/listing/<int:listing_id>')
def view_listing(listing_id):
    if listing_id not in listings:
        return "⚠️ الإعلان غير موجود."
    return render_template('view_listing.html', listing=listings[listing_id])

if __name__ == '__main__':
    app.run(debug=True)
