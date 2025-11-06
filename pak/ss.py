import socket

ss = socket.socket()
ss.bind(("localhost", 2137))
ss.listen(0)

try:
	while True:
		con, cli = ss.accept()
		data = con.recv(4096)

		print(con)
		print(cli)
		print(data)

		mrsm = "dupa"
		con.sendall(bytes("HTTP/1.1 200 OK\nContent-Type: text/plain\n\n{}".format(mrsm), "utf8"))

		con.close()
except Exception as ee:
	ss.close()
	raise ee
