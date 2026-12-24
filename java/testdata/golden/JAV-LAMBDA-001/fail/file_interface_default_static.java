// java-kind: library

package com.example;

public class FileInterfaceDefaultStatic {
    interface Handler {
        void handle(String a);

        default String describe() {
            return "handler";
        }

        static Handler none() {
            return null;
        }
    }

    Handler make() {
        return new Handler() {
            @Override
            public void handle(String a) {
            }
        };
    }
}
