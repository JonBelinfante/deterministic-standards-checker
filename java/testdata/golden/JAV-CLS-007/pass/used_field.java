// java-kind: library

package com.example;

public class UsedField {
    private int count;

    int next() {
        count = count + 1;
        return count;
    }
}
