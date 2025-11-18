import streamlit as st
from openai import OpenAI
import base64
from io import BytesIO
from PIL import Image
import requests

with st.sidebar:
    st.header("설정")
    api_key = st.text_input(
        label="OpenAI API Key",
        type="password",
        help="OpenAI API 키를 입력하세요"
    )
    image_model = st.selectbox(
        "이미지 생성 모델",
        options=["gpt-image-1-mini", "dall-e-3", "dall-e-2"],
        help="gpt-image-1-mini는 조직 인증이 필요할 수 있습니다"
    )

st.title("GPT-5-Mini 챗봇")

if api_key:
    client = OpenAI(api_key=api_key)
    
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    chat_prompt = st.text_input("질문을 입력하세요...", key="chat_input")
    if st.button("전송", key="chat_send", type="primary"):
        if chat_prompt:
            st.session_state.messages.append({"role": "user", "content": chat_prompt})
            with st.chat_message("user"):
                st.markdown(chat_prompt)
            
            with st.chat_message("assistant"):
                with st.spinner("응답을 생성하는 중..."):
                    try:
                        response = client.chat.completions.create(
                            model="gpt-5-mini",
                            messages=[
                                {"role": m["role"], "content": m["content"]}
                                for m in st.session_state.messages
                            ],
                            temperature=1
                        )
                        
                        assistant_response = response.choices[0].message.content
                        st.markdown(assistant_response)
                        
                        st.session_state.messages.append({"role": "assistant", "content": assistant_response})
                        
                    except Exception as e:
                        error_message = f"오류가 발생했습니다: {str(e)}"
                        st.error(error_message)
            st.rerun()
    
    st.divider()
    st.header("이미지 생성")
    
    image_prompt = st.text_input(
        "이미지 생성 프롬프트",
        placeholder="생성하고 싶은 이미지를 설명하세요..."
    )
    
    if st.button("이미지 생성", type="primary"):
        if image_prompt:
            with st.spinner("이미지를 생성하는 중..."):
                try:
                    match image_model:
                        case "dall-e-2":
                            response = client.images.generate(
                                model=image_model,
                                prompt=image_prompt,
                                size="1024x1024",
                                n=1
                            )
                        case "dall-e-3":
                            response = client.images.generate(
                                model=image_model,
                                prompt=image_prompt,
                                size="1024x1024",
                                quality="hd",
                                n=1
                            )
                        case _:
                            response = client.images.generate(
                                model=image_model,
                                prompt=image_prompt,
                                size="1024x1024",
                                quality="high",
                                n=1
                            )
                    
                    image_url = response.data[0].url
                    image_response = requests.get(image_url)
                    image_data = image_response.content
                    
                    image_b64 = base64.b64encode(image_data).decode('utf-8')
                    
                    image = Image.open(BytesIO(image_data))
                    
                    st.image(image, caption=image_prompt, use_container_width=True)
                    
                    st.session_state['last_image_b64'] = image_b64
                    
                except Exception as e:
                    error_message = f"이미지 생성 중 오류가 발생했습니다: {str(e)}"
                    st.error(error_message)
                    
                    if "organization must be verified" in str(e).lower() or "403" in str(e):
                        st.warning("""
                        **조직 인증이 필요합니다:**
                        - `gpt-image-1-mini` 모델을 사용하려면 조직 인증이 필요합니다
                        - [OpenAI 설정 페이지](https://platform.openai.com/settings/organization/general)에서 조직을 인증하세요
                        - 인증 후 최대 15분 정도 소요될 수 있습니다
                        - 또는 사이드바에서 `dall-e-3` 또는 `dall-e-2` 모델을 선택하세요
                        """)
        else:
            st.warning("프롬프트를 입력해주세요.")
else:
    st.markdown("""
    ### 사용 방법:
    1. 사이드바에서 OpenAI API 키를 입력하세요
    2. 하단의 입력창에 질문을 입력하세요
    3. Enter 키를 누르거나 전송 버튼을 클릭하세요
    4. 아래 이미지 생성 섹션에서 프롬프트를 입력하고 이미지를 생성할 수 있습니다
    """)
