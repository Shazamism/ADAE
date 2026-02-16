using UnityEngine;

public class AvatarController : MonoBehaviour
{
    public Animator animator;
    public enum AvatarState { Idle, Listening, Talking, Thinking }
    private AvatarState currentState = AvatarState.Idle;

    void Start()
    {
        if (animator == null) animator = GetComponent<Animator>();
    }

    public void SetState(AvatarState newState)
    {
        currentState = newState;
        UpdateAnimation();
    }

    private void UpdateAnimation()
    {
        // Reset all triggers
        animator.ResetTrigger("Idle");
        animator.ResetTrigger("Talk");
        animator.ResetTrigger("Listen");
        animator.ResetTrigger("Think");

        switch (currentState)
        {
            case AvatarState.Idle:
                animator.SetTrigger("Idle");
                break;
            case AvatarState.Talking:
                animator.SetBool("IsTalking", true);
                break;
            case AvatarState.Listening:
                animator.SetBool("IsTalking", false);
                animator.SetTrigger("Listen");
                break;
            case AvatarState.Thinking:
                animator.SetTrigger("Think");
                break;
        }
    }
    
    // Call this every frame with the current audio volume to drive mouth movement
    public void UpdateLipSync(float volume) 
    {
        // Placeholder for simple blendshape manipulation
        // SkinnedMeshRenderer.SetBlendShapeWeight(0, volume * 100);
    }
}
