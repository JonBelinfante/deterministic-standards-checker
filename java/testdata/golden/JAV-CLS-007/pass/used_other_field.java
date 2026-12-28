// java-kind: library

package com.example;

public class UsedOtherField {
    private int count;

    int compare(UsedOtherField other) {
        return other.count;
    }
}
