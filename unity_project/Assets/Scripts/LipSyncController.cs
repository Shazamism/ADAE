using UnityEngine;

public class LipSyncController : MonoBehaviour
{
    public AudioSource audioSource;
    public SkinnedMeshRenderer faceMesh;
    public int mouthBlendShapeIndex = 0;
    
    public float sensitivity = 100.0f;
    public float smoothTime = 0.05f;
    
    private float currentWeight = 0.0f;
    private float targetWeight = 0.0f;
    private float velocity = 0.0f;

    void Update()
    {
        if (audioSource.isPlaying)
        {
            float[] spectrum = new float[256];
            audioSource.GetSpectrumData(spectrum, 0, FFTWindow.Rectangular);
            
            // Calculate average volume
            float sum = 0;
            for (int i = 0; i < spectrum.Length; i++)
            {
                sum += spectrum[i];
            }
            float volume = sum / spectrum.Length;
            
            // Map volume to blend shape weight (0-100)
            targetWeight = Mathf.Clamp(volume * sensitivity * 100, 0, 100);
        }
        else
        {
            targetWeight = 0;
        }

        currentWeight = Mathf.SmoothDamp(currentWeight, targetWeight, ref velocity, smoothTime);
        
        if (faceMesh != null)
        {
            faceMesh.SetBlendShapeWeight(mouthBlendShapeIndex, currentWeight);
        }
    }
}
