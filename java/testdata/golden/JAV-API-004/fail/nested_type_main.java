// java-kind: application

package com.example;

public class NestedTypeMain {
    public static void main(String[] args) {
    }

    static class Inner {
        public static void main(String[] args) {
            System.exit(1);
        }
    }
}
