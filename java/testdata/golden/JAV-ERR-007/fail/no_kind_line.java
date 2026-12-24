package com.example;

public class NoKindLine {
    public int run() {
        try {
            work();
        } finally {
            return 1;
        }
    }

    private void work() {
    }
}
