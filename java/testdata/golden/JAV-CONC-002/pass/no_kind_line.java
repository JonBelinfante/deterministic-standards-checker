package com.example;

public class NoKindLine {
    private int count;

    public synchronized void increment() {
        count++;
    }
}
