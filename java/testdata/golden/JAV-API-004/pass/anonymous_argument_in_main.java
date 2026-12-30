// java-kind: application

package com.example;

public class AnonymousArgumentInMain {
    public static void main(String[] args) {
        Thread worker = new Thread(() -> System.exit(0)) {
        };
        worker.start();
    }
}
