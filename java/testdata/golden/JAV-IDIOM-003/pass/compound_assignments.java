// java-kind: library

package com.example;

public class CompoundAssignments {
    int total(int code) {
        int sum = 0;
        switch (code) {
            case 1 -> sum += 1;
            case 2 -> sum += 2;
            default -> sum += 10;
        }
        return sum;
    }
}
