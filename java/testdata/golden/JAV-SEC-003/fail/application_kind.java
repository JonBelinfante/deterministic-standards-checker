// java-kind: application

package com.example;

import java.io.ObjectInputStream;

public class ApplicationKind {
    public static void main(String[] args) throws Exception {
        ObjectInputStream stream = new ObjectInputStream(System.in);
        System.out.println(stream.readObject());
    }
}
