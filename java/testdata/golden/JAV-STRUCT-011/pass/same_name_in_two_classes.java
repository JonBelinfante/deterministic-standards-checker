// java-kind: library

package com.example;

public class SameNameInTwoClasses {
    void show(int value) {
    }

    static class Inner {
        void show(String value) {
        }
    }

    void hide() {
    }
}
