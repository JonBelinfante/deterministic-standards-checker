package com.example;

public class NoKindLine {
    public String pick(String name, String fallback) {
        return name != null ? name : fallback;
    }
}
