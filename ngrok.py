from pyngrok import ngrok

ngrok.set_auth_token("YOUR_NGROK_AUTH_TOKEN")  # optional if using auth
ngrok.set_ngrok_path(r"C:\ngrok\ngrok.exe")     # point to manual exe

public_url = ngrok.connect(5000)
print(public_url)
