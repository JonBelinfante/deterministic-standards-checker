// java-kind: application

package com.example;

public class AnonymousFieldInitialiser {
    public static void main(String[] args) {
        Object stop = new Object() {
            int x = System.exit(1);
        };
    }
}
