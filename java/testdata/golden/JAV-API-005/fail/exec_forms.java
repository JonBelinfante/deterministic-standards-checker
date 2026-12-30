// java-kind: library

package com.example;

public class ExecForms {
    public void run() throws Exception {
        Runtime.getRuntime().exec("ls -l");
        Runtime.getRuntime().exec(new String[] {"ls", "-l"});
        Runtime.getRuntime().exec("ls", new String[] {"HOME=/tmp"});
    }
}
