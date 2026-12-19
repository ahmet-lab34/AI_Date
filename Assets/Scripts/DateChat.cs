using System.Collections;
using UnityEngine;
using UnityEngine.UI;
using TMPro;
using LLMUnity; // the AI runs inside the game

// AI Date Night (Week 8 studio): sends what the player types to Mohi (an LLMAgent)
// and shows her reply in the speech bubble. The model runs on this PC, no internet.
// Her reply types out letter by letter while her mouth opens and closes, so she looks like she is talking.
public class DateChat : MonoBehaviour
{
    [SerializeField] LLMAgent date;          // Mohi, your AI date
    [SerializeField] TMP_InputField input;   // where the player types
    [SerializeField] TMP_Text dialogue;      // Mohi's speech bubble
    [SerializeField] Button sendButton;      // "Say it"

    // In-character line when the model fails or gives nothing back.
    [SerializeField] string fallbackLine = "(Mohi checks her phone... \"Tabi tabi, one second Ahmetjuk.\")";

    [Header("Talking")]
    [SerializeField] SpriteRenderer dateSprite; // the Mohi sprite in the scene
    [SerializeField] Sprite mouthClosed;
    [SerializeField] Sprite mouthOpen;
    [SerializeField] float lettersPerSecond = 35f;
    [SerializeField] float mouthFlapSeconds = 0.1f;   // how fast the mouth opens and closes
    [SerializeField] float commaPause = 0.12f;
    [SerializeField] float sentencePause = 0.3f;

    bool busy;          // thinking or talking: the player waits
    Coroutine speaking;

    void Start()
    {
        // Pressing Enter in the input field also sends the line.
        if (input != null) input.onSubmit.AddListener(_ => Talk());

        // Mohi says her opening line (the text already in the bubble) the same way.
        if (dialogue != null && !string.IsNullOrEmpty(dialogue.text))
        {
            busy = true;
            if (sendButton != null) sendButton.interactable = false;
            speaking = StartCoroutine(Speak(dialogue.text));
        }
    }

    void OnDestroy()
    {
        if (input != null) input.onSubmit.RemoveAllListeners();
    }

    public async void Talk()
    {
        if (busy) return;
        if (date == null || input == null || dialogue == null || sendButton == null)
        {
            Debug.LogError("DateChat: a field is empty. Drag Date, Input Field, Dialogue and Button into GameManager.");
            return;
        }
        if (string.IsNullOrWhiteSpace(input.text)) return;

        string line = input.text;
        input.text = "";
        busy = true;
        sendButton.interactable = false;
        SetMouth(false);
        dialogue.maxVisibleCharacters = int.MaxValue;
        dialogue.text = "...";

        string reply;
        try
        {
            reply = await date.Chat(line); // local model, no internet
        }
        catch (System.Exception e)
        {
            Debug.LogWarning("DateChat: " + e.Message);
            reply = null;
        }
        if (this == null) return; // scene closed while waiting

        if (string.IsNullOrWhiteSpace(reply)) reply = fallbackLine;
        if (speaking != null) StopCoroutine(speaking);
        speaking = StartCoroutine(Speak(reply.Trim()));
    }

    // Shows the text one letter at a time and moves the mouth while letters appear.
    IEnumerator Speak(string text)
    {
        dialogue.text = text;
        dialogue.maxVisibleCharacters = 0;
        dialogue.ForceMeshUpdate();
        int total = dialogue.textInfo.characterCount;

        float letterTime = 1f / Mathf.Max(1f, lettersPerSecond);
        float flapTimer = 0f;
        bool open = false;

        for (int i = 0; i < total; i++)
        {
            dialogue.maxVisibleCharacters = i + 1;
            char c = dialogue.textInfo.characterInfo[i].character;

            if (c == '.' || c == '!' || c == '?' || c == ',')
            {
                // Close the mouth for a short breath at punctuation.
                SetMouth(false);
                open = false;
                flapTimer = 0f;
                yield return new WaitForSeconds(c == ',' ? commaPause : sentencePause);
                continue;
            }

            flapTimer += letterTime;
            if (flapTimer >= mouthFlapSeconds && !char.IsWhiteSpace(c))
            {
                open = !open;
                SetMouth(open);
                flapTimer = 0f;
            }
            yield return new WaitForSeconds(letterTime);
        }

        dialogue.maxVisibleCharacters = int.MaxValue;
        SetMouth(false);
        speaking = null;
        busy = false;
        if (sendButton != null) sendButton.interactable = true;
        if (input != null) input.ActivateInputField(); // ready for the next line
    }

    void SetMouth(bool open)
    {
        if (dateSprite == null) return;
        Sprite s = open ? mouthOpen : mouthClosed;
        if (s != null) dateSprite.sprite = s;
    }
}
