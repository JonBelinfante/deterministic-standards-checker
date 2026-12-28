// java-kind: library

package com.example;

public class FieldAndMethodSameNameBothUsed {
    private int size;

    private int size() {
        return 0;
    }

    int run() {
        return size + size();
    }
}
