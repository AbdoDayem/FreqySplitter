#include <iostream>
#include <portaudio.h>

int SAMPLE_RATE = 44100;

typedef struct
{
    float left_phase;
    float right_phase;
} paTestData;

PaStreamParameters inputParameters(3, 2, paFloat32, 0);
PaStreamParameters outputParameters(5, 2, paFloat32, 0);

PaStream *stream;
static int patestCallback(const void *inputBuffer, void *outputBuffer,
                          unsigned long framesPerBuffer,
                          const PaStreamCallbackTimeInfo *timeInfo,
                          PaStreamCallbackFlags statusFlags,
                          void *userData)
{
    /* Cast data passed through stream to our structure. */
    paTestData *data = (paTestData *)userData;
    float *out = (float *)outputBuffer;
    unsigned int i;
    (void)inputBuffer; /* Prevent unused variable warning. */

    for (i = 0; i < framesPerBuffer; i++)
    {
        *out++ = data->left_phase;  /* left */
        *out++ = data->right_phase; /* right */
        /* Generate simple sawtooth phaser that ranges between -1.0 and 1.0. */
        data->left_phase += 0.01f;
        /* When signal reaches top, drop back down. */
        if (data->left_phase >= 1.0f)
            data->left_phase -= 2.0f;
        /* higher pitch so we can distinguish left and right. */
        data->right_phase += 0.03f;
        if (data->right_phase >= 1.0f)
            data->right_phase -= 2.0f;
    }
    return 0;
}

int main()
{

    /* This routine will be called by the PortAudio engine when audio is needed.
     * It may be called at interrupt level on some machines so don't do anything
     * that could mess up the system like calling malloc() or free().
     */

    Pa_Initialize();
    /* Open an audio I/O stream. */
    Pa_OpenStream(&stream,
                  2,         /* no input channels */
                  2,         /* stereo output */
                  paFloat32, /* 32 bit floating point output */
                  SAMPLE_RATE,
                  256,            /* frames per buffer, i.e. the number
                                         of sample frames that PortAudio will
                                         request from the callback. Many apps
                                         may want to use
                                         paFramesPerBufferUnspecified, which
                                         tells PortAudio to pick the best,
                                         possibly changing, buffer size.*/
                  patestCallback, /* this is your callback function */
                  &stream);
    std::cout
        << "hello world" << std::endl;
}