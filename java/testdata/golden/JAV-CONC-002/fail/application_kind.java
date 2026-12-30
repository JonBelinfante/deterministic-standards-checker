// java-kind: application

package com.example;

public class ApplicationKind {
    private int count;

    public static void main(String[] args) {
    }

    public synchronized void increment() {
        count++;
    }
}
