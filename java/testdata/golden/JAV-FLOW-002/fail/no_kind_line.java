package com.example;

public class NoKindLine {
    int pick(boolean ready, boolean late) {
        return ready ? 1 : late ? 2 : 0;
    }
}
