// java-kind: application

package com.example;

public class AnonymousConstructorArgument {
    public static void main(String[] args) {
        Object worker = new Thread(Runtime.getRuntime().halt(1)) {
        };
    }
}
