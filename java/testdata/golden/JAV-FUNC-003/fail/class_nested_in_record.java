// java-kind: library

package com.example;

public record ClassNestedInRecord(int total) {
    static class Sum {
        Sum(int total) {
        }

        Sum(int first, int second, int third, int fourth, int fifth, int sixth) {
            this(first + second + third + fourth + fifth + sixth);
        }
    }
}
