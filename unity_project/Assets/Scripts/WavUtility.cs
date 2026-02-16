using UnityEngine;
using System.IO;
using System.Text;

public static class WavUtility
{
    // Convert AudioClip to byte[] for WAV file
    public static byte[] FromAudioClip(AudioClip clip)
    {
        using (MemoryStream stream = new MemoryStream())
        {
            using (BinaryWriter writer = new BinaryWriter(stream))
            {
                // Parameters
                ushort channels = (ushort)clip.channels;
                int sampleRate = clip.frequency;
                ushort bitDepth = 16;
                int samples = clip.samples * channels;
                int bufferSize = samples * (bitDepth / 8);

                // Wav Header
                writer.Write(Encoding.UTF8.GetBytes("RIFF"));
                writer.Write(36 + bufferSize);
                writer.Write(Encoding.UTF8.GetBytes("WAVE"));
                writer.Write(Encoding.UTF8.GetBytes("fmt "));
                writer.Write(16);
                writer.Write((ushort)1); // PCM
                writer.Write(channels);
                writer.Write(sampleRate);
                writer.Write(sampleRate * channels * (bitDepth / 8));
                writer.Write((ushort)(channels * (bitDepth / 8)));
                writer.Write(bitDepth);
                writer.Write(Encoding.UTF8.GetBytes("data"));
                writer.Write(bufferSize);

                // Data
                float[] data = new float[clip.samples * clip.channels];
                clip.GetData(data, 0);

                // Rescale and write to buffer
                float rescaleFactor = 32767; // to short
                foreach (float sample in data)
                {
                    writer.Write((short)(sample * rescaleFactor));
                }
            }
            return stream.ToArray();
        }
    }
}
