// java-kind: library

package com.example;

public record Counter(int start) {
    public synchronized int next() {
        return start + 1;
    }
}
