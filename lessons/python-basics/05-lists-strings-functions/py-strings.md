## string ก็คือตัวอักษรเรียงกัน

น้องใช้ string มาตั้งแต่บทแรกแล้ว บทนี้พี่จะพาดูข้างในมันบ้าง ข่าวดีคือ string ทำงานคล้าย list มาก มันคือตัวอักษรหลายตัวเรียงกัน มีความยาว มี index เริ่มที่ 0 และตัดช่วงได้เหมือนกันทุกอย่าง

```python
s = "python"
print(len(s))  # 6
print(s[0])  # p
print(s[-1])  # n
print(s[1:4])  # yth
print(s[::-1])  # nohtyp
```

ช่องว่างก็นับเป็นตัวอักษรหนึ่งตัวนะ `len("a b")` ได้ 3 และขอ index เกินความยาวก็ได้ `IndexError` แบบเดียวกับ list

```python
s = "hello"
print(s[10])
```

```text
    print(s[10])
          ~^^^^
IndexError: string index out of range
```

## วนทีละตัวอักษร

พอน้องอยากดูทีละตัวอักษร `for` วนบน string ได้ตรง ๆ เลย ตัวอย่างนี้นับว่าคำหนึ่งมีสระภาษาอังกฤษกี่ตัว

```python
word = input()
count = 0
for ch in word:
    if ch in "aeiou":
        count += 1
print(count)
```

ป้อน `education` ได้

```text
5
```

`ch in "aeiou"` ถามว่าตัวอักษร `ch` อยู่ในข้อความ `"aeiou"` ไหม `in` ใช้กับ list ได้ด้วยนะ เช่น `3 in [1, 2, 3]` ได้ `True`

## string แก้ทีละตัวไม่ได้

ตรงนี้ต่างจาก list จุดใหญ่ที่พี่อยากให้จำ **string เปลี่ยนแปลงข้างในไม่ได้** ลองแก้ตัวอักษรตัวแรกดู

```python
s = "cat"
s[0] = "b"
```

```text
    s[0] = "b"
    ~^^^
TypeError: 'str' object does not support item assignment
```

ถ้าน้องอยากได้ข้อความที่ต่างไป ให้สร้าง string ใหม่ขึ้นมาแทน แล้วจะเก็บลงตัวแปรเดิมก็ได้

```python
s = "cat"
s = "b" + s[1:]
print(s)
```

```text
bat
```

`s[1:]` คือ `"at"` เอา `"b"` ไปต่อข้างหน้าได้ `"bat"` เป็น string ใหม่ แล้วใส่กลับลง `s`

## เมธอดที่ใช้บ่อย

string มีคำสั่งติดตัวให้เรียกผ่านจุด เช่น `s.upper()` คำสั่งที่เรียกผ่านจุดแบบนี้เรียกว่า **เมธอด** (method) น้องเคยใช้มาแล้วตัวหนึ่งคือ `.split()` เมธอดของ string ไม่แก้ตัวเดิม มันคืน string ใหม่ออกมาให้เสมอ

```python
s = "  Hello World  "
print(s.strip())  # Hello World
print("[" + s.upper() + "]")  # [  HELLO WORLD  ]
print(s.lower().strip())  # hello world
print("banana".count("a"))  # 3
print("banana".replace("a", "o"))  # bonono
print("-".join(["2026", "12", "14"]))  # 2026-12-14
```

* `.strip()` ตัดช่องว่างที่หัวและท้ายทิ้ง
* `.upper()` / `.lower()` เปลี่ยนเป็นตัวพิมพ์ใหญ่ / เล็กทั้งหมด (ช่องว่างยังอยู่ครบ วงเล็บเหลี่ยมในตัวอย่างใส่ไว้ให้เห็นช่องว่างเฉย ๆ)
* `.count(x)` นับว่า `x` โผล่กี่ครั้ง
* `.replace(a, b)` เปลี่ยนทุก `a` เป็น `b`
* `ตัวคั่น.join(list ของ string)` เอา string ใน list มาต่อกันโดยมีตัวคั่นคั่นกลาง กลับด้านกับ `.split()` พอดี

## อ่านทั้งบรรทัดที่มีช่องว่าง

`input()` อ่านทั้งบรรทัดมาเป็น string ก้อนเดียว ช่องว่างข้างในอยู่ครบ ถ้าโจทย์ให้ประโยคมา ก็ใช้ได้เลย ถ้าอยากได้ทีละคำค่อย `.split()`

```python
line = input()
words = line.split()
print(len(line), len(words))
print(words[-1])
```

ป้อน `I like to code` ได้

```text
14 4
code
```

พี่ขอเตือนเรื่องหนึ่ง ไฟล์ input ที่สร้างบน Windows บางทีมีตัวอักษรพิเศษ `\r` ซ่อนอยู่ท้ายบรรทัด มองไม่เห็นด้วยตาแต่ทำให้ `len` เกินมาหนึ่ง และทำให้ `line == "yes"` เป็นเท็จ ถ้าโจทย์ให้อ่านคำหรือประโยคมาเทียบ ใช้ `input().strip()` ไว้กันเหนียว ตัวเลขไม่ต้องห่วง เพราะ `int()` กับ `.split()` ข้ามช่องว่างพวกนี้ให้เอง

## ตัวอย่าง: palindrome

คำที่อ่านจากหน้าไปหลังกับหลังไปหน้าแล้วเหมือนกัน เช่น `level` หรือ `racecar` เรียกว่า palindrome ใช้ slicing ที่น้องรู้จักแล้ว เช็กได้ในบรรทัดเดียว

```python
word = input().strip()
if word == word[::-1]:
    print("yes")
else:
    print("no")
```

ป้อน `racecar` ได้

```text
yes
```

## ลองเขียนดู

input เป็นประโยคภาษาอังกฤษหนึ่งบรรทัด ให้พิมพ์ประโยคเดิมแต่ตัดสระ `a e i o u` ทั้งตัวพิมพ์เล็กและใหญ่ออกให้หมด เช่น input

```text
Python Is Fun
```

output คือ

```text
Pythn s Fn
```

:::hint ใบ้
string แก้ทีละตัวไม่ได้ ให้เริ่มจาก string ว่าง `""` แล้ววนทีละตัวอักษร ตัวไหนไม่ใช่สระก็เอามาต่อท้ายด้วย `+=` การเช็กสระทั้งเล็กและใหญ่ทำได้ด้วย `in "aeiouAEIOU"`
:::

:::solution
```python
line = input()
result = ""
for ch in line:
    if ch not in "aeiouAEIOU":
        result += ch
print(result)
```

```text
Pythn s Fn
```

`not in` คือ "ไม่อยู่ใน" ตรงข้ามกับ `in` ช่องว่างไม่ใช่สระ เลยถูกเก็บไว้ครบ คำว่า `Is` จึงเหลือ `s` ที่มีช่องว่างนำหน้า
:::

## สรุปสั้น ๆ

* string มี `len`, index (เริ่มที่ 0), index ติดลบ และ slicing เหมือน list
* `for ch in s` วนทีละตัวอักษร และ `x in s` เช็กว่ามีอยู่ไหม
* string แก้ทีละตัวไม่ได้ (`TypeError`) ต้องสร้างใหม่ เช่น `"b" + s[1:]`
* เมธอดไม่แก้ตัวเดิม คืนค่าใหม่: `strip`, `upper`, `lower`, `count`, `replace`, `split`, `join`
* อ่านคำหรือประโยคมาเทียบ ใช้ `input().strip()` กันตัวอักษรที่มองไม่เห็นท้ายบรรทัด
