# hangar-19
Welcome to our fortress tall; I'll take some time to show you around the wonders of physical reservoir computing!
# What is this even for?
- The entire point of this project is to mess around with the concept of physical reservoir computing (PRC) and my Muse 2 Headset! The headset can take in EEG signals which can be passed to various electrical components.
- I currently have my ESP32 dev board along with my Muse 2 headset. I was thinking of using the pyserial module online to send over the data that is taken from the headset, apply some kind of filter on it, send it to a few different "neurons," and then have it sent back as an output signal.
- This matches up with what I know as the Echo State Network, a neural network that keeps its hidden layers random and fixed. In this case, the fixed rules are the literal laws of physics, which I can't seem to break in these circumstances.
![A picture of an echo state network](images/image.png)
The image was taken from Wikipedia, just so you know.
# The "architecture"
- Look, look. I do know that the word is a pretty good buzzword that can annoy some at times, but I just had to use it. I could not control myself.
- We will start with the Brainflow framework, which will stream data from the Muse via Bluetooth. It's pretty neat.
- Then, I will implement high and low-pass filters on my own to filter the EEG data. It is even more neat than the framework. Also Notch filters since there is electrical noise in American power lines. Sweet.
- After, I will implement Welch's method for the final power estimation.
- Finally, I will have to write up the code to send to my ESP32 (LAFVIN) board to send and then read. This is going to be fun!
# The neuron model
- This can arguably be considered as much more tricky than the filter part, but I will be using the LIF model.
- This is also just a bunch of resistors and capacitors, so that's cool.
- There is also a GUI!