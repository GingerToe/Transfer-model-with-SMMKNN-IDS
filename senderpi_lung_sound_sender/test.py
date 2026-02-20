import glob
WAV_FOLDER = "/home/senderpi/lung_sound_sender/kaggle_wav_files/Audio_Files"
files = glob.glob(WAV_FOLDER + "/*.wav")
print(files)
