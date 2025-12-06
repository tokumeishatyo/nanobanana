import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageTk
from google import genai
from google.genai import types
import io

# Set appearance mode and default color theme
ctk.set_appearance_mode("System")  # Modes: "System", "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue", "green", "dark-blue"

class NanoBananaApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window configuration
        # Window configuration
        self.title("nanobanana pro 画像生成")
        self.geometry("1350x1275")

        # Layout configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1) # Preview area expands

        # --- Settings Area ---
        self.settings_frame = ctk.CTkFrame(self)
        self.settings_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        self.settings_frame.grid_columnconfigure(1, weight=1)

        self.api_key_label = ctk.CTkLabel(self.settings_frame, text="API Key:")
        self.api_key_label.grid(row=0, column=0, padx=10, pady=10)
        self.api_key_entry = ctk.CTkEntry(self.settings_frame, placeholder_text="Enter your Google GenAI API Key", show="*")
        self.api_key_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # Model label (Fixed to Pro)
        self.model_label = ctk.CTkLabel(self.settings_frame, text="Model: Gemini 3 Pro Image (Thinking)", text_color="gray")
        self.model_label.grid(row=0, column=2, padx=10, pady=10)

        # --- Input Area ---
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.input_frame.grid_columnconfigure(1, weight=1)

        # Prompt
        self.prompt_label = ctk.CTkLabel(self.input_frame, text="Prompt:")
        self.prompt_label.grid(row=0, column=0, padx=10, pady=(5,0), sticky="nw")
        
        self.prompt_text_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.prompt_text_frame.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        self.prompt_text_frame.grid_columnconfigure(0, weight=1)
        
        self.prompt_textbox = ctk.CTkTextbox(self.prompt_text_frame, height=80)
        self.prompt_textbox.grid(row=0, column=0, sticky="ew")
        self.prompt_textbox.bind("<KeyRelease>", lambda e: self.update_clear_btn_state(self.prompt_textbox, self.prompt_clear_btn))
        
        self.prompt_clear_btn = ctk.CTkButton(self.prompt_text_frame, text="Clear", width=50, height=25, fg_color="gray", state="disabled", command=lambda: self.clear_text(self.prompt_textbox, self.prompt_clear_btn))
        self.prompt_clear_btn.grid(row=0, column=1, padx=(5, 0), sticky="ne")

        # Negative Prompt
        self.neg_prompt_label = ctk.CTkLabel(self.input_frame, text="Negative\nPrompt:")
        self.neg_prompt_label.grid(row=1, column=0, padx=10, pady=(5,0), sticky="nw")
        
        self.neg_text_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.neg_text_frame.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        self.neg_text_frame.grid_columnconfigure(0, weight=1)

        self.neg_prompt_textbox = ctk.CTkTextbox(self.neg_text_frame, height=50)
        self.neg_prompt_textbox.grid(row=0, column=0, sticky="ew")
        self.neg_prompt_textbox.bind("<KeyRelease>", lambda e: self.update_clear_btn_state(self.neg_prompt_textbox, self.neg_clear_btn))
        
        self.neg_clear_btn = ctk.CTkButton(self.neg_text_frame, text="Clear", width=50, height=25, fg_color="gray", state="disabled", command=lambda: self.clear_text(self.neg_prompt_textbox, self.neg_clear_btn))
        self.neg_clear_btn.grid(row=0, column=1, padx=(5, 0), sticky="ne")

        # Reference Images
        self.ref_images_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.ref_images_frame.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        
        self.ref_image_paths = ["", "", ""]
        self.ref_image_entries = []
        
        for i in range(3):
            frame = ctk.CTkFrame(self.ref_images_frame, fg_color="transparent")
            frame.pack(fill="x", pady=2)
            
            lbl = ctk.CTkLabel(frame, text=f"Ref Img {i+1}:", width=60)
            lbl.pack(side="left")
            
            entry = ctk.CTkEntry(frame, placeholder_text="Image Path (Optional)")
            entry.pack(side="left", fill="x", expand=True, padx=5)
            self.ref_image_entries.append(entry)
            
            btn = ctk.CTkButton(frame, text="Browse", width=60, command=lambda idx=i: self.browse_image(idx))
            btn.pack(side="right")

        # Resolution Selection
        self.resolution_var = ctk.StringVar(value="2K")
        self.res_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.res_frame.grid(row=3, column=0, columnspan=2, padx=10, pady=(10, 0), sticky="w")
        
        ctk.CTkLabel(self.res_frame, text="Resolution:").pack(side="left", padx=(10, 5))
        
        for res in ["1K", "2K", "4K"]:
            ctk.CTkRadioButton(self.res_frame, text=res, variable=self.resolution_var, value=res).pack(side="left", padx=10)

        # Aspect Ratio Selection
        self.aspect_ratio_var = ctk.StringVar(value="1:1")
        self.ar_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.ar_frame.grid(row=4, column=0, columnspan=2, padx=10, pady=(5, 0), sticky="w")
        
        ctk.CTkLabel(self.ar_frame, text="Aspect Ratio:").pack(side="left", padx=(10, 5))
        
        for ar in ["1:1", "4:3", "3:4", "16:9", "9:16"]:
            ctk.CTkRadioButton(self.ar_frame, text=ar, variable=self.aspect_ratio_var, value=ar).pack(side="left", padx=5)

        # Generate Button
        self.generate_btn = ctk.CTkButton(self.input_frame, text="Generate / Regenerate", height=40, font=("Arial", 16, "bold"), command=self.start_generation_thread)
        self.generate_btn.grid(row=5, column=0, columnspan=2, padx=20, pady=15, sticky="ew")

        # --- Preview & Output Area ---
        self.preview_frame = ctk.CTkFrame(self)
        self.preview_frame.grid(row=2, column=0, padx=20, pady=(10, 20), sticky="nsew")
        self.preview_frame.grid_columnconfigure(0, weight=1)
        self.preview_frame.grid_rowconfigure(0, weight=1)

        self.image_display = ctk.CTkLabel(self.preview_frame, text="Generated image will appear here", fg_color=("gray85", "gray25"), corner_radius=10)
        self.image_display.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # Download Button
        self.download_btn = ctk.CTkButton(self.preview_frame, text="Download Image", state="disabled", command=self.save_image)
        self.download_btn.grid(row=1, column=0, padx=20, pady=10)

        self.generated_image = None
        
    def browse_image(self, idx):
        filename = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.webp")])
        if filename:
            self.ref_image_entries[idx].delete(0, tk.END)
            self.ref_image_entries[idx].insert(0, filename)

    def update_clear_btn_state(self, textbox, btn):
        text = textbox.get("1.0", "end-1c").strip()
        if text:
            # Standard Blue theme colors for CustomTkinter
            btn.configure(state="normal", fg_color=["#3B8ED0", "#1F6AA5"])
        else:
            btn.configure(state="disabled", fg_color="gray")

    def clear_text(self, textbox, btn):
        textbox.delete("1.0", tk.END)
        self.update_clear_btn_state(textbox, btn)

    def start_generation_thread(self):
        # Validation
        api_key = self.api_key_entry.get().strip()
        prompt = self.prompt_textbox.get("1.0", tk.END).strip()
        
        if not api_key:
            messagebox.showerror("Error", "Please enter your API Key.")
            return
        if not prompt:
            messagebox.showerror("Error", "Please enter a prompt.")
            return
        
        resolution = self.resolution_var.get()
        aspect_ratio = self.aspect_ratio_var.get()
        
        ref_paths = [e.get().strip() for e in self.ref_image_entries if e.get().strip()]
        for p in ref_paths:
            if not os.path.exists(p):
                messagebox.showerror("Error", f"Image file not found: {p}")
                return

        # UI Update
        self.generate_btn.configure(state="disabled", text="Generating...")
        self.download_btn.configure(state="disabled", text="Download Image")
        self.image_display.configure(text="Generating... Please wait.", image="")

        # Start Thread
        thread = threading.Thread(target=self.generate_image, args=(api_key, prompt, ref_paths, resolution, aspect_ratio))
        thread.start()

    def generate_image(self, api_key, prompt, ref_paths, resolution, aspect_ratio):
        try:
            client = genai.Client(api_key=api_key)
            
            contents = [prompt]
            
            # Add Negative Prompt if present
            neg_prompt = self.neg_prompt_textbox.get("1.0", tk.END).strip()
            # Note: Assuming appending it to prompt is the safest way if config param is uncertain, 
            # but usually for advanced models natural language works best. 
            # However, let's try to pass it in config if possible, but fallback to prompt for safety.
            # Using natural language instruction for negative prompt in content for now as it's very robust with Gemini 3.
            if neg_prompt:
                contents[0] += f"\n\nNegative prompt (exclude these elements): {neg_prompt}"

            # Add reference images
            for p in ref_paths:
                try:
                    pil_img = Image.open(p)
                    contents.append(pil_img)
                except Exception as e:
                    print(f"Error loading image {p}: {e}")

            # Call API
            # gemini-3-pro-image-preview
            response = client.models.generate_content(
                model="gemini-3-pro-image-preview",
                contents=contents,
                config=types.GenerateContentConfig(
                    image_config=types.ImageConfig(
                        image_size=resolution,
                        aspect_ratio=aspect_ratio
                    )
                )
            )

            # Process Response
            generated_img_data = None
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    generated_img_data = part.inline_data.data
                    break
            
            if generated_img_data:
                # Convert to PIL Image
                image_bytes = io.BytesIO(generated_img_data)
                self.generated_image = Image.open(image_bytes)
                
                # Update UI in main thread
                self.after(0, self.update_preview)
            else:
                 self.after(0, lambda: messagebox.showerror("Error", "No image data returned from API."))
                 self.after(0, self.reset_ui)

        except Exception as e:
            err_msg = str(e)
            self.after(0, lambda: messagebox.showerror("API Error", f"An error occurred:\n{err_msg}"))
            self.after(0, self.reset_ui)

    def update_preview(self):
        if self.generated_image:
            # Resize for preview (keep aspect ratio)
            display_size = (600, 600)
            img_copy = self.generated_image.copy()
            img_copy.thumbnail(display_size, Image.Resampling.LANCZOS)
            
            ctk_img = ctk.CTkImage(light_image=img_copy, dark_image=img_copy, size=img_copy.size)
            
            self.image_display.configure(image=ctk_img, text="")
            self.download_btn.configure(state="normal")
        
        self.reset_ui()

    def reset_ui(self):
        self.generate_btn.configure(state="normal", text="Generate / Regenerate")

    def save_image(self):
        if not self.generated_image:
            return
            
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG file", "*.png"), ("JPEG file", "*.jpg"), ("All files", "*.*")]
        )
        if filename:
            try:
                self.generated_image.save(filename)
                messagebox.showinfo("Success", "Image saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {e}")

if __name__ == "__main__":
    app = NanoBananaApp()
    app.mainloop()
