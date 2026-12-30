package com.example;

public class NoKindLine {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException e) {
        }
    }
}
