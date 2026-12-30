// java-kind: library

package com.example;

public class FieldAndMethodSameNameBothUnused {
    private int size;

    private int size() {
        return 0;
    }
}
