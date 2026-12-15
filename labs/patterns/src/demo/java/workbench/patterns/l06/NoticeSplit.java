package workbench.patterns.l06;

import java.util.ArrayList;
import java.util.List;

/** The worked example: four notice classes with two reasons to change, and then the same notices with a bridge. */
public class NoticeSplit {

    // two services that we cannot change. Each has its own method and its own arguments.
    static final class TextService { void text(String phone, String words) { System.out.println("SMS   " + phone + ": " + words); } }
    static final class MailServer { void mail(String address, String subject, String words) { System.out.println("EMAIL " + address + " [" + subject + "]: " + words); } }

    // before: one class for each pair of a notice and a channel
    record OnItsWaySms(TextService texts, String order) { void send(String to) { texts.text(to, "order " + order + " is on its way"); } }
    record OnItsWayEmail(MailServer mail, String order) { void send(String to) { mail.mail(to, "Your order", "order " + order + " is on its way"); } }
    record SoldOutSms(TextService texts, String item) { void send(String to) { texts.text(to, item + " is sold out"); } }
    record SoldOutEmail(MailServer mail, String item) { void send(String to) { mail.mail(to, "Your order", item + " is sold out"); } }

    // after, side 1: how the words travel. Each channel is an adapter for one service.
    interface Channel { void deliver(String to, String words); }
    record Sms(TextService texts) implements Channel {
        public void deliver(String to, String words) { texts.text(to, words); }
    }
    record Email(MailServer mail) implements Channel {
        public void deliver(String to, String words) { mail.mail(to, "Your order", words); }
    }

    // after, side 2: what the shop says. Each notice has a channel.
    record OnItsWay(Channel channel, String order) {
        void send(String to) { channel.deliver(to, "order " + order + " is on its way"); }
    }
    record SoldOut(Channel channel, String item) {
        void send(String to) { channel.deliver(to, item + " is sold out"); }
    }

    public static void main(String[] args) {
        new OnItsWaySms(new TextService(), "7781").send("Ana");
        new OnItsWay(new Sms(new TextService()), "7781").send("Ana");
        new OnItsWay(new Email(new MailServer()), "7781").send("Ana");

        List<String> sent = new ArrayList<>();
        new SoldOut((to, words) -> sent.add(to + ": " + words), "rye bread").send("Ben");      // a channel for a test
        System.out.println("a test got " + sent);
    }
}
