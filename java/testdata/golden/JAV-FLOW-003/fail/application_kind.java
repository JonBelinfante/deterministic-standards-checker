// java-kind: application

package com.example;

public class ApplicationKind {
    public static void main(String[] args) {
        System.out.println(check(args.length));
    }

    static boolean check(int n) {
        if (n > 0) {
            return true;
        }
        return false;
    }
}
