// java-kind: library

package com.example;

public class LabelOneLetter {
    void search(int[] values) {
        a: for (int i = 0; i < values.length; i++) {
            break a;
        }
    }
}
