using UnityEngine;
using System.Collections;

public class GameManager : MonoBehaviour
{
    public APIClient apiClient;
    public AudioManager audioManager;
    public AvatarController avatarController;

    private bool isProcessing = false;

    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Space) && !isProcessing)
        {
            StartListening();
        }
        if (Input.GetKeyUp(KeyCode.Space) && !isProcessing)
        {
            StopListeningAndSubmit();
        }
    }

    void StartListening()
    {
        avatarController.SetState(AvatarController.AvatarState.Listening);
        audioManager.StartRecording();
    }

    void StopListeningAndSubmit()
    {
        avatarController.SetState(AvatarController.AvatarState.Thinking);
        byte[] audioData = audioManager.StopRecording();
        isProcessing = true;

        // 1. Send Audio to STT
        StartCoroutine(apiClient.UploadAudio("/transcribe", audioData, OnTranscribeSuccess, OnError));
    }

    void OnTranscribeSuccess(string jsonResponse)
    {
        // Parse JSON to get text
        var response = JsonUtility.FromJson<TranscribeResponse>(jsonResponse);
        Debug.Log("User Said: " + response.text);

        // 2. Send Text to LLM (Decomposer)
        string payload = "{\"topic\": \"" + response.text + "\"}";
        StartCoroutine(apiClient.PostRequest("/decompose", payload, OnDecomposeSuccess, OnError));
    }

    void OnDecomposeSuccess(string jsonResponse)
    {
        // Parse JSON
        var response = JsonUtility.FromJson<DecomposeResponse>(jsonResponse);
        
        Debug.Log("AI Concept: " + response.concept);
        Debug.Log("AI Narration: " + response.narration);

        // 3. Play Video & Audio (Future: Parallel)
        // For now, just synthesize the narration
        string ttsPayload = "{\"text\": \"" + response.narration + "\"}";
        StartCoroutine(apiClient.PostRequest("/speak", ttsPayload, OnSpeakSuccess, OnError));
    }

    void OnSpeakSuccess(string jsonResponse)
    {
        var response = JsonUtility.FromJson<SpeakResponse>(jsonResponse);
        avatarController.SetState(AvatarController.AvatarState.Talking);
        
        // Construct full URL if relative
        string fullUrl = response.audio_url.StartsWith("http") ? response.audio_url : apiClient.ServerUrl + response.audio_url;
        Debug.Log("Playing Audio from: " + fullUrl);
        audioManager.PlayAudio(fullUrl);
        isProcessing = false;
    }

    void OnError(string error)
    {
        Debug.LogError("API Error: " + error);
        avatarController.SetState(AvatarController.AvatarState.Idle);
        isProcessing = false;
    }
}

[System.Serializable]
public class TranscribeResponse { public string text; }
[System.Serializable]
public class DecomposeResponse { public string concept; public string narration; public string video_url; }
[System.Serializable]
public class SpeakResponse { public string audio_url; }
