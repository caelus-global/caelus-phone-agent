import os
from flask import Flask, request, Response, url_for
from twilio.twiml.voice_response import VoiceResponse, Gather

app = Flask(__name__)

VOICE = "Polly.Amy"
GOV_URL = "https://www.gov.uk/government/news/business-rates-revaluation-2026"
GATEWAY_URL = "https://www.gov.uk/introduction-to-business-rates/getting-professional-advice"


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def twiml(r):
    return Response(str(r), mimetype="text/xml")


def say(r, text):
    r.say(text, voice=VOICE)
    r.pause(length=1)


def end(r, message=None):
    if message:
        say(r, message)
    r.hangup()
    return twiml(r)


def dtmf(action, num_digits=1, timeout=10):
    return Gather(num_digits=num_digits, action=action, method="POST", timeout=timeout)


# ─────────────────────────────────────────────────────────────────────────────
# Error handlers
# ─────────────────────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    r = VoiceResponse()
    say(r, "I'm sorry, something went wrong. Returning you to the main menu.")
    r.redirect(url_for("main_menu"))
    return twiml(r), 200


@app.errorhandler(500)
def server_error(e):
    r = VoiceResponse()
    say(r, "I'm sorry, there was a technical problem. Returning you to the main menu.")
    r.redirect(url_for("main_menu"))
    return twiml(r), 200


# ─────────────────────────────────────────────────────────────────────────────
# MAIN MENU
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/voice", methods=["GET", "POST"])
def main_menu():
    r = VoiceResponse()
    g = dtmf(url_for("main_choice"))
    g.say(
        "Welcome to Caelus Partners. "
        "Press 1 for news about the 2026 rating list. "
        "Press 2 for help with a new appeal for the 2026 list. "
        "Press 3 for help with an ongoing appeal. "
        "Press 4 for help with your Government Gateway account.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("main_menu"))
    return twiml(r)


@app.route("/voice/choice", methods=["POST"])
def main_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    routes = {"1": "opt1_menu", "2": "opt2", "3": "opt3_menu", "4": "opt4"}
    if d in routes:
        r.redirect(url_for(routes[d]))
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("main_menu"))
    return twiml(r)


# ─────────────────────────────────────────────────────────────────────────────
# OPTION 1 – 2026 RATING LIST NEWS
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/opt1", methods=["POST"])
def opt1_menu():
    r = VoiceResponse()
    g = dtmf(url_for("opt1_choice"))
    g.say(
        "Press 1 to hear changes made by the Valuation Office. "
        "Press 2 to hear how these changes impact your business.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("opt1_menu"))
    return twiml(r)


@app.route("/opt1/choice", methods=["POST"])
def opt1_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        say(r,
            "The Valuation Office Agency completed the 2026 revaluation on the 1st of April 2026, "
            "assigning new rateable values to all non-domestic properties in England and Wales. "
            "These values are based on the estimated open market rental value of your property as at the 1st of April 2024. "
            "The new list replaces the 2023 list, which was based on 2021 rental values. "
            "For many businesses in retail, hospitality, and logistics, rateable values have changed significantly."
        )
    elif d == "2":
        say(r,
            "The impact of the 2026 revaluation depends on how your rateable value has moved relative to the market average. "
            "If your value has increased more than average, your rates bill may rise — though transitional relief can phase in larger increases gradually. "
            "If your value has fallen, you may see a reduction in your annual rates bill from April 2026. "
            "Small business rates relief and other exemptions continue to apply where eligible."
        )
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("opt1_menu"))
        return twiml(r)
    # Both branches end with the gov.uk URL
    say(r,
        "To read more about the changes to the 2026 rating list, "
        "please visit: " + GOV_URL
    )
    r.hangup()
    return twiml(r)


# ─────────────────────────────────────────────────────────────────────────────
# OPTION 2 – NEW APPEALS
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/opt2", methods=["POST"])
def opt2():
    r = VoiceResponse()
    return end(r,
        "Caelus Partners only worked prior to the new rating list and are no longer setting up new appeals. "
        "All new appeals must now be completed directly through the Valuation Office. "
        "Thank you for calling."
    )


# ─────────────────────────────────────────────────────────────────────────────
# OPTION 3 – ONGOING APPEALS
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/opt3", methods=["POST"])
def opt3_menu():
    r = VoiceResponse()
    g = dtmf(url_for("opt3_choice"))
    g.say(
        "Press 1 for help with a 2023 appeal. "
        "Press 2 for help with a 2026 appeal.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("opt3_menu"))
    return twiml(r)


@app.route("/opt3/choice", methods=["POST"])
def opt3_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        return end(r, "Caelus Partners only worked towards the 2026 list. Thank you.")
    elif d == "2":
        r.redirect(url_for("opt3_2026"))
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("opt3_menu"))
    return twiml(r)


# 2026 appeal sub-menu
@app.route("/opt3/2026", methods=["POST"])
def opt3_2026():
    r = VoiceResponse()
    g = dtmf(url_for("opt3_2026_choice"))
    g.say(
        "Press 1 if you have submitted your appeal. "
        "Press 2 if you have created an account but not yet submitted.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("opt3_2026"))
    return twiml(r)


@app.route("/opt3/2026/choice", methods=["POST"])
def opt3_2026_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        r.redirect(url_for("opt3_submitted"))
    elif d == "2":
        return end(r,
            "Now that your Government Gateway account is set up, the next step is to formally submit your Check. "
            "Log in to your account at gov.uk, search for your property, and select the option to check your rateable value. "
            "It is important to submit as early as possible, as deadlines may apply. "
            "Thank you for calling Caelus Partners."
        )
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("opt3_2026"))
    return twiml(r)


# Appeal submitted — agent vs consultation
@app.route("/opt3/submitted", methods=["POST"])
def opt3_submitted():
    r = VoiceResponse()
    g = dtmf(url_for("opt3_submitted_choice"))
    g.say(
        "Press 1 if you are using Caelus Partners as your rating agent. "
        "Press 2 if you are submitting your own appeal but want consultation help.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("opt3_submitted"))
    return twiml(r)


@app.route("/opt3/submitted/choice", methods=["POST"])
def opt3_submitted_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        return end(r,
            "The Valuation Office has made changes in how appeals are accepted for the 2026 rating list. "
            "This means Caelus Partners can now only offer consultation support. "
            "To hear how to get your appeal accepted with consultation help, please redial and select the consultation option. "
            "Thank you."
        )
    elif d == "2":
        r.redirect(url_for("consultation_menu"))
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("opt3_submitted"))
    return twiml(r)


# Consultation menu — 2023 or 2026
@app.route("/opt3/consultation", methods=["POST"])
def consultation_menu():
    r = VoiceResponse()
    g = dtmf(url_for("consultation_choice"))
    g.say(
        "Press 1 for advice on your 2023 rateable value. "
        "Press 2 for advice on the 2026 rating list.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("consultation_menu"))
    return twiml(r)


@app.route("/opt3/consultation/choice", methods=["POST"])
def consultation_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        return end(r, "Caelus Partners do not provide consultation for the 2023 list. Thank you.")
    elif d == "2":
        r.redirect(url_for("consultation_2026"))
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("consultation_menu"))
    return twiml(r)


# 2026 consultation advice menu
@app.route("/opt3/consultation/2026", methods=["POST"])
def consultation_2026():
    r = VoiceResponse()
    g = dtmf(url_for("consultation_2026_choice"))
    g.say(
        "What type of advice are you looking for? "
        "Press 1 for rateable value changes. "
        "Press 2 for property changes. "
        "Press 3 to add another property.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("consultation_2026"))
    return twiml(r)


@app.route("/opt3/consultation/2026/choice", methods=["POST"])
def consultation_2026_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        r.redirect(url_for("rv_changes_menu"))
    elif d == "2":
        return end(r,
            "All property changes must be submitted directly to the Valuation Office. "
            "Thank you for calling Caelus Partners."
        )
    elif d == "3":
        return end(r,
            "To add another property to your appeal, please log in to your Government Gateway account and select Add Property. "
            "Thank you for calling Caelus Partners."
        )
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("consultation_2026"))
    return twiml(r)


# ─────────────────────────────────────────────────────────────────────────────
# RATEABLE VALUE CHANGES
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/rv/changes", methods=["POST"])
def rv_changes_menu():
    r = VoiceResponse()
    g = dtmf(url_for("rv_changes_choice"))
    g.say(
        "Press 1 if your rateable value is higher than expected. "
        "Press 2 if you are happy with your new rateable value.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("rv_changes_menu"))
    return twiml(r)


@app.route("/rv/changes/choice", methods=["POST"])
def rv_changes_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        r.redirect(url_for("rv_higher"))
    elif d == "2":
        return end(r,
            "We are glad you are pleased with your new rateable value. "
            "Thank you for using our service."
        )
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("rv_changes_menu"))
    return twiml(r)


# RV higher than expected
@app.route("/rv/higher", methods=["POST"])
def rv_higher():
    r = VoiceResponse()
    g = dtmf(url_for("rv_higher_choice"))
    g.say(
        "We are sorry to hear that your rateable value is higher than expected. "
        "We provide expert consultation to help with this. "
        "Press 1 if your business rates payments have increased since the 2023 list. "
        "Press 2 if your payments have decreased since the 2023 list.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("rv_higher"))
    return twiml(r)


@app.route("/rv/higher/choice", methods=["POST"])
def rv_higher_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        r.redirect(url_for("rv_reason_speech", attempt="1"))
    elif d == "2":
        return end(r,
            "We are glad your business rates payments have decreased since the last rating list. "
            "Thank you for your support."
        )
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("rv_higher"))
    return twiml(r)


# ─────────────────────────────────────────────────────────────────────────────
# VOICE INPUT – reason for increase (3 attempts then DTMF fallback)
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/rv/reason/<attempt>", methods=["GET", "POST"])
def rv_reason_speech(attempt):
    r = VoiceResponse()
    attempt_num = int(attempt)

    prompt = "Please briefly explain why you believe your business rates have increased."
    g = Gather(
        input="speech",
        timeout=7,
        action=url_for("rv_reason_handle", attempt=attempt),
        method="POST",
        speech_timeout="auto",
    )
    g.say(prompt, voice=VOICE)
    r.append(g)
    # If no speech detected within timeout, Twilio hits the action URL with no SpeechResult
    r.redirect(url_for("rv_reason_handle", attempt=attempt))
    return twiml(r)


@app.route("/rv/reason/<attempt>/handle", methods=["POST"])
def rv_reason_handle(attempt):
    speech = request.form.get("SpeechResult", "").strip()
    attempt_num = int(attempt)
    r = VoiceResponse()

    if speech:
        # Something was said — fall through to DTMF options regardless
        say(r, "Thank you. Based on what you have shared, please choose one of the following options:")
        r.redirect(url_for("rv_reason_dtmf"))
        return twiml(r)

    # Nothing heard
    if attempt_num < 3:
        say(r, "Sorry, I didn't quite get that.")
        next_attempt = str(attempt_num + 1)
        r.redirect(url_for("rv_reason_speech", attempt=next_attempt))
    else:
        # Third failure — fall back to DTMF
        say(r,
            "I couldn't quite understand your reasoning. "
            "Please choose one of the following options:"
        )
        r.redirect(url_for("rv_reason_dtmf"))
    return twiml(r)


# DTMF fallback after voice input
@app.route("/rv/reason/dtmf", methods=["GET", "POST"])
def rv_reason_dtmf():
    r = VoiceResponse()
    g = dtmf(url_for("rv_reason_dtmf_choice"))
    g.say(
        "Press 1 if you have made changes to the property. "
        "Press 2 to check your business rates relief status. "
        "Press 3 if you believe there is an error.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("rv_reason_dtmf"))
    return twiml(r)


@app.route("/rv/reason/dtmf/choice", methods=["POST"])
def rv_reason_dtmf_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        return end(r,
            "All changes made to your property must be formally submitted to the Valuation Office directly by you. "
            "Please contact the Valuation Office to update your details. "
            "Thank you."
        )
    elif d == "2":
        r.redirect(url_for("relief_menu"))
    elif d == "3":
        return end(r,
            "If you believe your rateable value is incorrect, please contact the Valuation Office immediately, "
            "as only they have the authority to correct errors. "
            "Thank you for calling Caelus Partners."
        )
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("rv_reason_dtmf"))
    return twiml(r)


# Relief status sub-menu
@app.route("/relief", methods=["POST"])
def relief_menu():
    r = VoiceResponse()
    g = dtmf(url_for("relief_choice"))
    g.say(
        "Press 1 if your rateable value is at or under twelve thousand pounds. "
        "Press 2 if your rateable value is over twelve thousand pounds.",
        voice=VOICE,
    )
    r.append(g)
    r.redirect(url_for("relief_menu"))
    return twiml(r)


@app.route("/relief/choice", methods=["POST"])
def relief_choice():
    d = request.form.get("Digits", "")
    r = VoiceResponse()
    if d == "1":
        return end(r,
            "All businesses with a rateable value at or under twelve thousand pounds are exempt from business rates, "
            "as they qualify for full Small Business Rates Relief. "
            "Thank you."
        )
    elif d == "2":
        return end(r,
            "The Valuation Office has made changes to business rates relief this year. "
            "To hear more about these changes, please redial and select the option for rating list updates. "
            "Thank you."
        )
    else:
        say(r, "I didn't catch that. Let me repeat your options.")
        r.redirect(url_for("relief_menu"))
    return twiml(r)


# ─────────────────────────────────────────────────────────────────────────────
# OPTION 4 – GOVERNMENT GATEWAY HELP
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/opt4", methods=["POST"])
def opt4():
    r = VoiceResponse()
    return end(r,
        "For help with your Government Gateway account, please visit: " + GATEWAY_URL + ". "
        "Thank you for calling Caelus Partners."
    )


# ─────────────────────────────────────────────────────────────────────────────
# Run
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
