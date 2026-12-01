# python-kind: library
"""parser"""
import re
class parser:
    def __init__(self,text):
        self.text=text
    def run(self):
        try:
            return re.match(self.text, "abc")
        except:
            pass
