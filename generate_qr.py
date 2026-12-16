
import qrcode

# CampusBite website address
website_url = "https://campusbite-xg4l.onrender.com/"# Generate QR code
qr = qrcode.QRCode(
    version=1,
    box_size=10,
    border=4
)

qr.add_data(website_url)
qr.make(fit=True)

# Create QR image
image = qr.make_image(
    fill_color="black",
    back_color="white"
)

# Save QR code
image.save("campusbite_qr.png")

print("CampusBite QR Code created successfully!")
