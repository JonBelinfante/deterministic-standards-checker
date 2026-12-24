// java-kind: library

package com.example;

public class MainInLibrary {
    public static void main(String[] args) {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private static void work() {
    }
}
