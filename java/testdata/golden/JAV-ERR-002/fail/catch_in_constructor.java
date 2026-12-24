// java-kind: application

package com.example;

public class CatchInConstructor {
    public CatchInConstructor() {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    public static void main(String[] args) {
    }

    private void work() {
    }
}
