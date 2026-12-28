// java-kind: library

package com.example;

public class TypesJudged {
    enum Color {
        RED;

        private void paint() {}
    }

    record Point(int x, int y) {
        private int sum() {
            return 0;
        }
    }

    interface Shape {
        private int area() {
            return 0;
        }
    }
}
