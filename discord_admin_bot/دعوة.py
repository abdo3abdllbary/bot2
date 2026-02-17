# generate_invite.py
import discord
from discord import Permissions

def generate_invite_link(client_id: str, permissions: Permissions) -> str:
    """
    توليد رابط دعوة لبوت ديسكورد باستخدام client_id والصلاحيات.
    """
    # تحويل الصلاحيات إلى قيمة عددية
    permissions_value = permissions.value
    
    # بناء الرابط
    base_url = "https://discord.com/api/oauth2/authorize"
    invite_link = f"{base_url}?client_id={client_id}&permissions={permissions_value}&scope=bot%20applications.commands"
    return invite_link

def main():
    print("=== إنشاء رابط دعوة لبوت ديسكورد ===\n")
    
    # الحصول على Client ID من المستخدم
    client_id = input("أدخل Client ID الخاص بالبوت (يمكنك إيجاده في Developer Portal): ").strip()
    
    # تعريف الصلاحيات التي يحتاجها البوت (بناءً على الأوامر الموجودة)
    permissions = Permissions()
    permissions.update(
        kick_members=True,           # لطرد الأعضاء
        ban_members=True,            # لحظر الأعضاء
        manage_messages=True,        # لمسح الرسائل وإدارة الرسائل
        manage_roles=True,           # لإضافة/إزالة رتبة الكتم
        read_messages=True,          # لقراءة الرسائل
        send_messages=True,          # لإرسال الرسائل
        embed_links=True,            # لإرسال الـ Embeds
        attach_files=True,           # لإرفاق الملفات (إذا لزم الأمر)
        read_message_history=True,   # لقراءة تاريخ الرسائل (لأمر clear)
        add_reactions=True,          # لإضافة تفاعلات
        use_slash_commands=True,     # لاستخدام الأوامر المائلة
        moderate_members=True,       # لإدارة الوقت (Timeout) إذا استخدمت
    )
    
    # عرض الصلاحيات المحددة
    print("\nالصلاحيات التي سيتم طلبها:")
    for perm_name, value in permissions:
        if value:
            print(f"  ✅ {perm_name}")
    
    # توليد الرابط
    invite_link = generate_invite_link(client_id, permissions)
    
    print("\n✅ تم إنشاء رابط الدعوة:")
    print(invite_link)
    print("\nانسخ هذا الرابط وافتحه في متصفحك، ثم اختر السيرفر الذي تريد إضافة البوت إليه.")
    print("تأكد أن لديك صلاحية 'إدارة السيرفر' (Manage Server) في السيرفر الذي تختاره.")

if __name__ == "__main__":
    main()