# assistente.py
import speech_recognition as sr
import pyttsx3
import webbrowser
import wikipedia
import time
from geopy.geocoders import Nominatim
import urllib.parse

# --------- Configurações TTS ---------
tts_engine = pyttsx3.init()
# configurações (voz, rate) - opcional
tts_engine.setProperty('rate', 150)  # velocidade
voices = tts_engine.getProperty('voices')
# tenta escolher voz em pt_BR (pode variar por SO)
for v in voices:
    if 'pt' in v.languages or 'brazil' in v.name.lower() or 'br' in v.id.lower():
        tts_engine.setProperty('voice', v.id)
        break

def speak(text):
    print("ASSISTENTE:", text)
    tts_engine.say(text)
    tts_engine.runAndWait()

# --------- Configurações STT ---------
recognizer = sr.Recognizer()
mic = sr.Microphone()  # usa microfone padrão

def listen(timeout=5, phrase_time_limit=6):
    """Escuta e retorna texto (ou None)."""
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.6)
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            # usa reconhecimento do Google (requer internet). Alternativa: VOSK offline.
            text = recognizer.recognize_google(audio, language='pt-BR')
            return text.lower()
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            # falha de rede/serviço
            print("Erro no serviço de reconhecimento:", e)
            return None

# --------- Funções de ação ---------
def abrir_wikipedia(query):
    try:
        speak(f"Pesquisando {query} na Wikipedia...")
        summary = wikipedia.summary(query, sentences=2, auto_suggest=True, redirect=True)
        speak(summary)
        # abrir página no browser
        url = "https://pt.wikipedia.org/wiki/" + urllib.parse.quote(query.replace(' ', '_'))
        webbrowser.open(url)
    except Exception as e:
        print("Erro Wikipedia:", e)
        speak("Não encontrei informações claras na Wikipedia sobre isso.")

def abrir_youtube(query):
    speak(f"Procurando {query} no YouTube")
    q = urllib.parse.quote(query)
    webbrowser.open(f"https://www.youtube.com/results?search_query={q}")

def localizar_farmacia(location_text=None):
    speak("Vou procurar farmácias próximas.")
    geolocator = Nominatim(user_agent="assistente_virtual_exemplo")
    if location_text:
        # se usuário falou localização (ex: "em São Paulo")
        try:
            loc = geolocator.geocode(location_text, timeout=10)
            if loc:
                query = urllib.parse.quote(f"farmácia perto de {loc.latitude},{loc.longitude}")
                webbrowser.open(f"https://www.google.com/maps/search/farmácia+perto+de/@{loc.latitude},{loc.longitude},14z")
                speak(f"Abrindo mapa com farmácias perto de {loc.address}.")
                return
        except Exception as e:
            print("geocode erro:", e)

    # fallback: abrir busca geral (user pode preencher cidade manualmente)
    webbrowser.open("https://www.google.com/maps/search/farmácia+próxima")
    speak("Abri o mapa com farmácias próximas. Se quiser, diga a cidade ou endereço para uma busca mais precisa.")

# --------- Interpretador simples de comandos (keywords) ---------
def interpretar_comando(text):
    # retorna (intent, dados)
    if not text:
        return None, None

    # ativação por palavra (opcional)
    ativadores = ["assistente", "oi assistente", "ei assistente", "hey assistente"]
    activated = any(a in text for a in ativadores)
    # permite sem ativador também se preferir
    # if not activated:
    #     return None, None

    # intents
    if "wikipedia" in text or "wikipédia" in text or "pesquisa sobre" in text or "quem é" in text:
        # extrair tema simples
        tema = text.replace("pesquise", "").replace("pesquisar", "").replace("wikipedia", "").replace("wikipédia","")
        for w in ativadores:
            tema = tema.replace(w, "")
        tema = tema.replace("por favor", "").replace("pesquisa sobre", "").strip()
        if tema == "" or tema is None:
            # tenta pedir tema
            return "ask_wikipedia", None
        return "wikipedia", tema

    if "youtube" in text or "vídeo" in text or "toca" in text and "youtube" in text:
        # extrair query
        q = text.replace("procura", "").replace("procure", "").replace("no youtube","").strip()
        for w in ativadores:
            q = q.replace(w, "")
        if q == "":
            return "ask_youtube", None
        return "youtube", q

    if "farmácia" in text or "farmacia" in text or "remédio" in text:
        # tenta extrair cidade "em <cidade>"
        # muito simples: pega parte após "em"
        if "em " in text:
            loc = text.split("em ",1)[1]
            return "farmacia", loc
        return "farmacia", None

    if "sair" in text or "até logo" in text or "tchau" in text:
        return "sair", None

    # fallback: nenhuma intenção encontrada
    return "unknown", text

# --------- Loop principal ---------
def main():
    speak("Olá! Sou sua assistente. Diga 'assistente' antes do comando. Diga 'sair' para encerrar.")
    time.sleep(0.5)
    while True:
        speak("Ouvir comando...")
        text = listen(timeout=6, phrase_time_limit=6)
        print("Você disse:", text)
        intent, data = interpretar_comando(text)
        if intent is None:
            continue
        if intent == "ask_wikipedia":
            speak("Sobre o que você quer que eu pesquise na Wikipedia?")
            tema = listen(timeout=6, phrase_time_limit=6)
            if tema:
                abrir_wikipedia(tema)
            else:
                speak("Não entendi o tema.")
            continue
        if intent == "wikipedia":
            abrir_wikipedia(data)
            continue
        if intent == "ask_youtube":
            speak("O que você quer ver no YouTube?")
            q = listen(timeout=6, phrase_time_limit=6)
            if q:
                abrir_youtube(q)
            else:
                speak("Não entendi a busca.")
            continue
        if intent == "youtube":
            abrir_youtube(data)
            continue
        if intent == "farmacia":
            localizar_farmacia(data)
            continue
        if intent == "sair":
            speak("Encerrando. Até mais!")
            break
        if intent == "unknown":
            speak("Desculpe, não entendi. Repita, por favor.")

if __name__ == "__main__":
    main()
