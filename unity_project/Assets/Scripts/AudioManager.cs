using UnityEngine;
using System.Collections;
using System.IO;

public class AudioManager : MonoBehaviour
{
    private AudioClip recording;
    private bool isRecording = false;
    private string microphoneDevice;

    public AudioSource audioSource;

    void Start()
    {
        if (Microphone.devices.Length > 0)
        {
            microphoneDevice = Microphone.devices[0];
        }
    }

    public void StartRecording()
    {
        if (microphoneDevice == null) return;
        isRecording = true;
        recording = Microphone.Start(microphoneDevice, false, 30, 44100);
    }

    public byte[] StopRecording()
    {
        if (!isRecording) return null;
        isRecording = false;
        Microphone.End(microphoneDevice);
        
        // Convert AudioClip to WAV byte array (Simplified)
        return WavUtility.FromAudioClip(recording); 
    }

    public void PlayAudio(string url)
    {
        StartCoroutine(DownloadAndPlay(url));
    }

    private IEnumerator DownloadAndPlay(string url)
    {
        using (var www = UnityEngine.Networking.UnityWebRequestMultimedia.GetAudioClip(url, AudioType.UNKNOWN))
        {
            yield return www.SendWebRequest();
            if (www.result == UnityEngine.Networking.UnityWebRequest.Result.Success)
            {
                AudioClip clip = UnityEngine.Networking.DownloadHandlerAudioClip.GetContent(www);
                audioSource.clip = clip;
                audioSource.Play();
            }
        }
    }
}
