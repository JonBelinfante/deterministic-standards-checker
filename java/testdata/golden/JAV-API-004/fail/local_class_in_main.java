// java-kind: application

package com.example;

public class LocalClassInMain {
    public static void main(String[] args) {
        class Stopper {
            void stop() {
                System.exit(1);
            }
        }
        new Stopper().stop();
    }
}
