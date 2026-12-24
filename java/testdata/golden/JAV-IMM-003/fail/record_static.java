// java-kind: library

package com.example;

public record RecordStatic(int id) {
    private static int count = 0;
}
