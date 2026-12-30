// java-kind: application

package com.example;

public class ApplicationKind {
    public static void main(String[] args) {
        int size = args.length > 1 ? 2 : args.length > 0 ? 1 : 0;
        System.out.println(size);
    }
}
