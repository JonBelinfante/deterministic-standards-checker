// java-kind: library

package com.example;

public class CallsNotJudged {
    void run() {
        Helper.Go();
        Runnable task = Helper::Go;
    }
}
