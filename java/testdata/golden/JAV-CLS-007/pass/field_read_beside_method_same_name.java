// java-kind: library

package com.example;

public class FieldReadBesideMethodSameName {
    private int size;

    int size() {
        return size;
    }
}
