### import 

import os
os.environ["KERAS_BACKEND"] = "torch"
import sys

import numpy as np

import keras
from keras import layers

from PIL import Image
import string 

from beam_search_stal import beam_search

### constants

characters = string.digits + string.ascii_lowercase

img_width = 200
img_height = 50

max_length = 8

oov_token = '|'
num2char_uni = np.asarray([oov_token] + list(characters), dtype=str)

### preproc

def preproc_image_uni_pil(img_path, resize_h=img_height, resize_w=img_width):
    img = Image.open(img_path)
    img = img.resize((resize_w, resize_h)) #Image.Resampling.BICUBIC
    img = np.array(img)[..., [0]]
    img = img.astype(np.float32)/255.
    # img = np.transpose(img, [1, 0, 2])
    # img = img[None, ...]
    return img

preproc_image_uni = preproc_image_uni_pil

def preproc_label_uni(label):
    return np.asarray([np.where(num2char_uni==c)[0][0] for c in label])

def decode_batch_predictions_uni(pred):
    return [beam_search(pred_in[:, :], num2char_uni) for pred_in in pred]

### modex

downsample_factor = 8

def build_model_infer():
    input_img = layers.Input(
        shape=(img_height, img_width, 1), 
        name="in_image", 
        dtype="float32",
    )
    x = input_img

    x = layers.Conv2D(
        64,
        (3, 3),
        activation="relu",
        kernel_initializer="he_normal",
        padding="same",
        name="Conv1",
    )(x)
    x = layers.MaxPooling2D((2, 2), name="pool1")(x)
    x = layers.Conv2D(
        128,
        (3, 3),
        activation="relu",
        kernel_initializer="he_normal",
        padding="same",
        name="Conv2",
    )(x)
    x = layers.MaxPooling2D((2, 2), name="pool2")(x)
    x = layers.Conv2D(
        512,
        (3, 3),
        activation="relu",
        kernel_initializer="he_normal",
        padding="same",
        name="Conv3",
    )(x)
    x = layers.MaxPooling2D((2, 2), name="pool3")(x)

    new_shape = ((img_width // downsample_factor) * (img_height // downsample_factor), 512,)
    x = layers.Reshape(target_shape=new_shape, name="reshape")(x)
    x = layers.Dense(512, activation="relu", name="dense1")(x)
    x = layers.Dropout(0.2)(x)

    x = layers.Bidirectional(layers.LSTM(
        256, return_sequences=True, dropout=0.25, name="lstm1"), name="bidir1")(x)
    x = layers.Bidirectional(layers.LSTM(
        256 , return_sequences=True, dropout=0.25, name="lstm2"), name="bidir2")(x)
    
    x = layers.Dense(
        len(num2char_uni) +1, activation="softmax", name="dense2")(x)
    output = x

    model = keras.models.Model(
        inputs=input_img, 
        outputs=output, 
        name="ocr_model_infer"
    )
    return model

modex = build_model_infer()
modex.load_weights('''./modex.weights.h5''')

### exec

#fna_in = sys.argv[1]
#mx_in = preproc_image_uni(fna_in)[None]
#mx_op = modex.predict(mx_in)
#tx_op = decode_batch_predictions_uni(mx_op)
#print(tx_op[0])

### exec but wo init

import socket

ss = socket.socket()
ss_source = sys.argv[1]
ss_binding = ("localhost", int(sys.argv[2]))
ss.bind(ss_binding)
ss.listen(0)
print(ss_binding)

try:
	while True:
		con, cli = ss.accept()
		try:
			#data = con.recv(4096)

			mx_in = preproc_image_uni(ss_source)[None]
			mx_op = modex.predict(mx_in)
			tx_op = decode_batch_predictions_uni(mx_op)
			mrsm = str(tx_op[0])

			con.sendall(bytes("HTTP/1.1 200 OK\nContent-Type: text/plain\n\n{}".format(mrsm), "utf8"))
		except KeyboardInterrupt as ee: 
			raise ee
		except Exception as ee:
			print(str(ee))
		con.close()
except Exception as ee:
	ss.close()
	raise ee
