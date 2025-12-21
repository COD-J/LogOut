# custom = "This is a custom string."
# print(custom.upper())
# print(len(custom))
# print(custom.replace("custom", "special"))
# print(custom.split())
# print(custom.strip())
# print("pro" in custom)  # same as find but only tells in //bool format
# print(custom.find("string"))  # returns the index
#
# numbers
# x = 1
# x = 1.1
# x = 1 + 2j  # complex number a+bi
#
# print(abs(-x))
# print(type(x))  # tells the type of the input
# change = print(ord("l") + ord("a") + ord("w") + ord("y") + ord("e") + ord#("r"))  # changes char in to its assigned ascii
# print(change)  # changes int to float

# temprature = int(input("What is the temprature outside? ")
#                  )  # converts to intiger
# if temprature > 30:
#     print("It's a hot day")
# if temprature <= 7:
#     print("It's a cold day")
# if 10 < temprature <= 25:
#     print("It's a nice warm day")
# else:
#     print("the number you typed is geographically Impossible")


text = input("Enter a text to decript: ")
ascii_values = [ord(char) for char in text]
print(", ".join(map(str, ascii_values)))

# Manually enter ASCII codes
ascii_input = input("Enter ASCII codes (separated by comma and space): ")
# Clean input to handle spaces, commas, or list brackets
codes = ascii_input.replace('[', '').replace(']', '').replace(',', ' ').split()
decoded_text = "".join([chr(int(code)) for code in codes])
print(decoded_text)
