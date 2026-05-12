import tkinter as tk
from tkinter import ttk, messagebox
import clips

# Función para ejecutar el motor lógico y actualizar el recuadro de trazabilidad
def actualizar_motor(*args):
    fallo = combo_fallo.get()
    costas = combo_costas.get()
    dolo = combo_dolo.get()
    
    try:
        # 1. Inicializar el entorno
        env = clips.Environment()
        env.clear()
        
        # 2. Definir Plantillas y Reglas
        reglas_y_plantillas = [
            "(deftemplate hecho-fallo (slot tipo))",
            "(deftemplate hecho-costas (slot valor))",
            "(deftemplate hecho-dolo (slot valor))",
            "(deftemplate recomendacion (slot accion))",
            "(deftemplate traza (slot mensaje))",
            
            """(defrule r1_cobro_costas
                (hecho-fallo (tipo "Favorable"))
                (hecho-costas (valor "Si"))
                =>
                (assert (recomendacion (accion "Iniciar tramite de remision de documentacion para cobro de costas procesales.")))
                (assert (traza (mensaje "R01 - Cobro_Costas"))))""",
                
            """(defrule r2_archivo_favorable
                (hecho-fallo (tipo "Favorable"))
                (hecho-costas (valor "No"))
                =>
                (assert (recomendacion (accion "Proceder al archivo del proceso judicial.")))
                (assert (traza (mensaje "R02 - Archivo_Favorable"))))""",
                
            """(defrule r3_accion_repeticion
                (hecho-fallo (tipo "Desfavorable"))
                (hecho-dolo (valor "Si"))
                =>
                (assert (recomendacion (accion "Iniciar analisis de procedencia de la accion de repeticion.")))
                (assert (traza (mensaje "R03 - Accion_Repeticion"))))""",
                
            """(defrule r4_archivo_desfavorable
                (hecho-fallo (tipo "Desfavorable"))
                (hecho-dolo (valor "No"))
                =>
                (assert (recomendacion (accion "Proceder al archivo del proceso judicial.")))
                (assert (traza (mensaje "R04 - Archivo_Desfavorable"))))"""
        ]
        
        for elemento in reglas_y_plantillas:
            env.build(elemento)
        
        # 3. Insertar hechos según lo que esté seleccionado
        if fallo:
            env.assert_string(f'(hecho-fallo (tipo "{fallo}"))')
        if fallo == "Favorable" and costas:
            env.assert_string(f'(hecho-costas (valor "{costas}"))')
        elif fallo == "Desfavorable" and dolo:
            env.assert_string(f'(hecho-dolo (valor "{dolo}"))')
            
        # 4. Ejecutar motor
        env.run()
        
        # 5. Recolectar datos para el recuadro pequeño
        hechos_lista = []
        regla_activada = "Esperando condiciones..."
        
        for fact in env.facts():
            nombre = fact.template.name
            if nombre == 'initial-fact': continue
            if nombre == 'traza':
                regla_activada = fact['mensaje']
            elif nombre != 'recomendacion':
                hechos_lista.append(str(fact))
        
        # 6. Actualizar el recuadro (Trazabilidad en tiempo real)
        txt_traza.config(state="normal")
        txt_traza.delete(1.0, tk.END)
        txt_traza.insert(tk.END, "HECHOS:\n")
        if not hechos_lista: txt_traza.insert(tk.END, " (Vacío)\n")
        for h in hechos_lista:
            txt_traza.insert(tk.END, f" • {h}\n")
        txt_traza.insert(tk.END, f"\nREGLA: {regla_activada}")
        txt_traza.config(state="disabled")
        
        return env # Lo retornamos para que el botón azul pueda usar el resultado final

    except Exception as e:
        print(f"Error: {e}")

def mostrar_resultado_final():
    # Esta función solo se activa al dar clic al botón azul
    env = actualizar_motor()
    encontrado = False
    for fact in env.facts():
        if fact.template.name == 'recomendacion':
            lbl_resultado.config(text=f"RECOMENDACIÓN FINAL:\n{fact['accion']}", fg="#0052cc")
            encontrado = True
            break
    if not encontrado:
        messagebox.showinfo("Incompleto", "Por favor complete todas las opciones para ver la recomendación.")

def gestionar_seleccion(event):
    # Controla qué combos se activan y actualiza el motor
    val = combo_fallo.get()
    if val == "Favorable":
        combo_costas.config(state="readonly")
        combo_dolo.set(""); combo_dolo.config(state="disabled")
    else:
        combo_dolo.config(state="readonly")
        combo_costas.set(""); combo_costas.config(state="disabled")
    
    actualizar_motor()

# --- INTERFAZ ---
root = tk.Tk()
root.title("Envigado 2026")
root.geometry("450x550")

tk.Label(root, text="Sistema Experto Jurídico", font=("Arial", 13, "bold")).pack(pady=10)

# 1. Campos de selección
f_inputs = tk.Frame(root, padx=20)
f_inputs.pack(fill="x")

tk.Label(f_inputs, text="Fallo:").grid(row=0, column=0, sticky="w")
combo_fallo = ttk.Combobox(f_inputs, values=["Favorable", "Desfavorable"], state="readonly", width=18)
combo_fallo.grid(row=0, column=1, pady=5, padx=5)
combo_fallo.bind("<<ComboboxSelected>>", gestionar_seleccion)

tk.Label(f_inputs, text="¿Costas?").grid(row=1, column=0, sticky="w")
combo_costas = ttk.Combobox(f_inputs, values=["Si", "No"], state="disabled", width=18)
combo_costas.grid(row=1, column=1, pady=5, padx=5)
combo_costas.bind("<<ComboboxSelected>>", actualizar_motor)

tk.Label(f_inputs, text="¿Dolo?").grid(row=2, column=0, sticky="w")
combo_dolo = ttk.Combobox(f_inputs, values=["Si", "No"], state="disabled", width=18)
combo_dolo.grid(row=2, column=1, pady=5, padx=5)
combo_dolo.bind("<<ComboboxSelected>>", actualizar_motor)

# 2. Recuadro de trazabilidad ANTES del botón y más PEQUEÑO
tk.Label(root, text="Trazabilidad (Hechos y Reglas):", font=("Arial", 9, "italic")).pack(pady=(15,0))
txt_traza = tk.Text(root, height=6, width=70, bg="#f9f9f9", font=("Consolas", 8), state="disabled")
txt_traza.pack(padx=20, pady=5)

# 3. Botón de Consultar
btn = tk.Button(root, text="CONSULTAR ACCIÓN", command=mostrar_resultado_final, bg="#0052cc", fg="white", font=("Arial", 10, "bold"))
btn.pack(pady=15)

# 4. Resultado final
lbl_resultado = tk.Label(root, text="", wraplength=380, font=("Arial", 10, "bold"))
lbl_resultado.pack(pady=5)

actualizar_motor() # Inicializar recuadro vacío
root.mainloop()