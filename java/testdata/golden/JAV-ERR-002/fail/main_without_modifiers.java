// java-kind: application

package com.example;

public class MainWithoutModifiers {
    void main(String[] args) {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
